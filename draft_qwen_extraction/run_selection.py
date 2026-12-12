"""Select excerpts from 20 complete FinQA dev pages with the local Ollama model."""
import argparse
import fcntl
import gzip
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from llm_pilot import run_dev as pilot

SYSTEM = (
    "Select the items most relevant to answering the question. Return a JSON array of exactly "
    "the requested number of distinct integer item IDs, most relevant first. Use only the listed "
    "items. Output IDs only."
)
OPTIONS = {"temperature": 0, "seed": 508, "num_ctx": 4096, "num_predict": 512}


def prepare():
    old_dir = ROOT / "llm_pilot/dev_qwen35_9b"
    old_inputs = (old_dir / "inputs.jsonl").read_bytes()
    old_protocol = json.loads((old_dir / "protocol.json").read_bytes())
    raw = (ROOT / "dev.json").read_bytes()
    archive = (ROOT / "verification/final_runs/dev/rankings.jsonl.gz").read_bytes()
    checks = {"input_sha256": pilot.sha(old_inputs), "split_sha256": pilot.sha(raw),
              "rankings_sha256": pilot.sha(archive)}
    if any(old_protocol[key] != value for key, value in checks.items()):
        raise ValueError("Prior sample, development split or rankings changed.")
    prior = [json.loads(line) for line in old_inputs.splitlines()]
    entries = {x["id"]: x for x in json.loads(raw)}
    keys = {r["id"]: r["keys"] for r in map(json.loads, gzip.decompress(archive).splitlines())}
    pages = []
    for case in range(1, 21):
        pair = [r for r in prior if r["case"] == case]
        if len(pair) != 2 or {r["method"] for r in pair} != {"tfidf", "minilm"} or pair[0]["id"] != pair[1]["id"]:
            raise ValueError(f"Unexpected archived pair in case {case}")
        qid = pair[0]["id"]
        entry = entries[qid]
        items = pilot.make_page(entry)
        if list(items) != keys[qid] or entry["qa"]["question"] != pair[0]["question"]:
            raise ValueError(f"Candidate order or question changed in {qid}")
        numbered = [{"number": i, "id": key, "text": txt}
                    for i, (key, txt) in enumerate(items.items(), 1)]
        pages.append({"case": case, "id": qid, "question": pair[0]["question"],
                      "k": len(items) // 2, "items": numbered})
    if len({row["id"] for row in pages}) != 20 or len(prior) != 40:
        raise ValueError("Unexpected sample size")
    return pages, checks


def user_message(row):
    lines = "\n".join(f"[{item['number']}] {item['text']}" for item in row["items"])
    return f"Question: {row['question']}\nSelect {row['k']} of {len(row['items'])} items.\nItems:\n{lines}"


def schema(k, n):
    return {"type": "array", "items": {"type": "integer", "minimum": 1, "maximum": n},
            "minItems": k, "maxItems": k, "uniqueItems": True}


def select(row):
    n, k = len(row["items"]), row["k"]
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": user_message(row)}]
    payload = {"model": pilot.MODEL, "messages": messages, "options": OPTIONS,
               "format": schema(k, n), "think": False, "stream": False}
    start = datetime.now(timezone.utc).isoformat()
    t = time.perf_counter()
    reply = pilot.api("chat", payload)
    elapsed = time.perf_counter() - t
    if not reply.get("done") or reply.get("model") != pilot.MODEL:
        raise ValueError(f"Incomplete response or unexpected model for case {row['case']}")
    return {"case": row["case"], "id": row["id"], "started_utc": start,
            "elapsed_seconds": elapsed, "content": reply["message"]["content"],
            **{key: reply[key] for key in ("done_reason", "prompt_eval_count", "eval_count")},
            "ollama": reply}


def run(out):
    rows, checks = prepare()
    inputs = pilot.jsonl(rows)
    pilot.keep_identical(out / "inputs.jsonl", inputs)
    protocol = {"model": pilot.MODEL, "digest": pilot.DIGEST, "split": "dev",
                "previous_pilot_hashes": checks, "inputs_sha256": pilot.sha(inputs.encode()),
                "system": SYSTEM, "options": OPTIONS, "think": False, "stream": False,
                "schema_example_for_k_3_n_6": schema(3, 6),
                "user_template": "Question: {question}\nSelect {k} of {n} items.\nItems:\n[1] {text} ...",
                "order": "Frozen candidate order, all pre/post text followed by all table rows, header included.",
                "budget": "k = floor(n/2). One independent call per question. One-based integer IDs.",
                "scoring": "First response only, no repair. Require normal stop, JSON array, exactly k distinct"
                           " in-range integers. Invalid output fails end-to-end complete coverage;"
                           " compare valid outputs separately. Compare annotated item identities."}
    pilot.keep_identical(out / "protocol.json", json.dumps(protocol, indent=2) + "\n")
    path = out / "outputs.jsonl"
    records = [json.loads(line) for line in path.read_bytes().splitlines()] if path.exists() else []
    if [(r["case"], r["id"]) for r in records] != [(r["case"], r["id"]) for r in rows[:len(records)]]:
        raise ValueError("Output sequence differs from input sequence")
    if len(records) < len(rows):
        pilot.keep_identical(out / "model.json", json.dumps(pilot.check_model(), indent=2) + "\n")
    for row in rows[len(records):]:
        rec = select(row)
        records.append(rec)
        pilot.write_atomic(path, pilot.jsonl(records))
        print(f"{rec['case']:02d}/20 {rec['id']}  {rec['elapsed_seconds']:.2f}s  "
              f"{rec['prompt_eval_count']}+{rec['eval_count']} tokens  {rec['done_reason']}", flush=True)
        if rec["prompt_eval_count"] + OPTIONS["num_predict"] >= OPTIONS["num_ctx"]:
            raise ValueError("Could not verify full prompt fits with the reserved output.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=HERE)
    out = cli.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    lock = os.open(out, os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(out)
    finally:
        os.close(lock)
