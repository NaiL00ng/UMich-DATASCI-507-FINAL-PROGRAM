"""Generate paired summaries locally from 20 length-stratified FinQA development questions."""
import argparse
import fcntl
import gzip
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verification.evidence_audit import make_page

MODEL = "qwen3.5:9b"
DIGEST = "d63f830f28d515fefea546f213fca7a75e9dd5176ef51a6deabc952d1c99a911"
BASE = "http://127.0.0.1:11434/api/"
OPTIONS = {"temperature": 0, "seed": 508, "num_predict": 160, "num_ctx": 4096}
METHODS = ("tfidf", "minilm")
SYSTEM = (
    "Summarize the evidence for the question in two or three concise English sentences. "
    "Use only the supplied excerpt. Preserve relevant dates, amounts and units, and cite item IDs "
    "in square brackets for every substantive claim. If the necessary inputs are present, give the "
    "answer and show the arithmetic when needed. If an input, period or unit needed to answer is "
    "missing or ambiguous, say what is missing. Do not guess or rely on outside knowledge."
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def jsonl(rows):
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def write_atomic(path, text):
    with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
        temp = f.name
    os.replace(temp, path)


def keep_identical(path, text):
    if not path.exists():
        write_atomic(path, text)
    elif path.read_text(encoding="utf-8") != text:
        raise ValueError(f"Existing {path.name} differs. Use a fresh output directory.")


def prepare():
    archive_path = ROOT / "verification/final_runs/dev/rankings.jsonl.gz"
    record_bytes = archive_path.with_name("run.json").read_bytes()
    record = json.loads(record_bytes)
    freeze = json.loads((ROOT / "verification/final_runs/freeze_manifest.json").read_bytes())
    if sha(record_bytes) != freeze["archives_sha256"]["verification/final_runs/dev/run.json"]:
        raise ValueError("Development run record differs from the freeze manifest.")
    raw, archive = (ROOT / "dev.json").read_bytes(), archive_path.read_bytes()
    settings = (ROOT / "verification/freeze_settings.json").read_bytes()
    hashes = {"split_sha256": sha(raw), "rankings_sha256": sha(archive), "settings_sha256": sha(settings)}
    if any(record[key] != digest for key, digest in hashes.items()):
        raise ValueError("Frozen development input checksum mismatch.")
    entries = {r["id"]: r for r in json.loads(raw)}
    rankings = [json.loads(line) for line in gzip.decompress(archive).splitlines()]

    def combined_length(r):
        k = len(r["keys"]) // 2
        return sum(r["tokens"][i] for m in METHODS for i in r["order"][m][:k])

    ordered = sorted(rankings, key=lambda r: (combined_length(r), r["id"]))
    quartiles = [ordered[q*len(ordered)//4:(q+1)*len(ordered)//4] for q in range(4)]
    inputs = []
    for q, group in enumerate(quartiles, 1):
        selected = sorted(group, key=lambda r: sha(("508|" + r["id"]).encode()))[:5]
        for rank in selected:
            case = len(inputs) // 2 + 1
            entry = entries[rank["id"]]
            page = make_page(entry)
            if list(page) != rank["keys"] or entry["filename"] != rank["page"]:
                raise ValueError(f"Page mismatch for {rank['id']}.")
            n = len(page)
            for method in (METHODS if case % 2 else METHODS[::-1]):
                idx = rank["order"][method][:n//2]
                keys = [rank["keys"][i] for i in idx]
                inputs.append(dict(case=case, id=rank["id"], method=method, length_quartile=q,
                                   question=entry["qa"]["question"], page=rank["page"], page_items=n,
                                   excerpt_tokens=sum(rank["tokens"][i] for i in idx),
                                   items=[{"id": key, "text": page[key]} for key in keys]))
    return inputs, hashes


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def api(endpoint, payload=None):
    opener = build_opener(ProxyHandler({}), NoRedirect())
    body = None if payload is None else json.dumps(payload).encode()
    request = Request(BASE + endpoint, data=body, headers={"Content-Type": "application/json"})
    try:
        with opener.open(request, timeout=180) as response:
            return json.load(response)
    except HTTPError as error:
        raise RuntimeError(f"Ollama {endpoint}: HTTP {error.code}: "
                           f"{error.read(1500).decode(errors='replace')}") from error


def check_model():
    tag = next((r for r in api("tags")["models"] if r["name"] == MODEL), {})
    if tag.get("digest") != DIGEST or tag.get("remote_host") or tag.get("remote_model"):
        raise ValueError("The verified local model is unavailable or its digest changed.")
    shown = api("show", {"model": MODEL})
    if shown.get("remote_host") or shown.get("remote_model"):
        raise ValueError("This pilot requires a local model.")
    details = shown["details"]
    return dict(ollama_version=api("version")["version"], model=MODEL, digest=DIGEST,
                details={key: details.get(key) for key in
                         ("format", "parameter_size", "quantization_level", "runner")})


def messages(row):
    lines = "\n".join(f"[{item['id']}] {item['text']}" for item in row["items"])
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Question: {row['question']}\n\nExcerpt:\n{lines}"}]


def generate(row):
    payload = dict(model=MODEL, messages=messages(row), options=OPTIONS, think=False, stream=False)
    started = datetime.now(timezone.utc).isoformat()
    t = time.perf_counter()
    reply = api("chat", payload)
    elapsed = time.perf_counter() - t
    if not reply.get("done") or reply.get("model") != MODEL:
        raise ValueError("Incomplete response or unexpected model.")
    metrics = {k: reply.get(k) for k in ("prompt_eval_count", "eval_count", "total_duration",
                                         "load_duration", "prompt_eval_duration", "eval_duration")}
    return dict(case=row["case"], id=row["id"], method=row["method"], started_utc=started,
                elapsed_seconds=elapsed, content=reply["message"]["content"],
                done_reason=reply.get("done_reason"), **metrics)


def run(args):
    inputs, hashes = prepare()
    input_text = jsonl(inputs)
    keep_identical(args.out / "inputs.jsonl", input_text)
    protocol = dict(model=MODEL, digest=DIGEST, input_sha256=sha(input_text.encode()), **hashes,
                    system=SYSTEM, options=OPTIONS, think=False, item_budget_pct=50,
                    selection="Sort by combined frozen excerpt token counts then question ID; "
                              "floor quartile boundaries; take 5 lowest SHA256('508|'+ID) per quartile. "
                              "Alternate method order across selected question pairs.")
    keep_identical(args.out / "protocol.json", json.dumps(protocol, indent=2) + "\n")
    if args.prepare_only:
        print(f"Prepared {len(inputs)} excerpts.")
        return

    output = args.out / "outputs.jsonl"
    records = [json.loads(s) for s in output.read_bytes().splitlines()] if output.exists() else []
    expected = [(x["case"], x["id"], x["method"]) for x in inputs]
    if [(x["case"], x["id"], x["method"]) for x in records] != expected[:len(records)]:
        raise ValueError("Saved outputs do not match the frozen input sequence.")
    if len(records) < args.limit:
        keep_identical(args.out / "model.json", json.dumps(check_model(), indent=2) + "\n")
    for row in inputs[len(records):args.limit]:
        result = generate(row)
        records.append(result)
        write_atomic(output, jsonl(records))
        print(f"{len(records):02d}/40  {row['id']}  {row['method']}  "
              f"{result['elapsed_seconds']:.1f}s  {result['done_reason']}", flush=True)
        n = result["prompt_eval_count"]
        if n is None or n >= OPTIONS["num_ctx"] - OPTIONS["num_predict"]:
            raise ValueError("Input context length unverified or near the context cap. Inspect this output.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=Path(__file__).parent / "dev_qwen35_9b")
    cli.add_argument("--prepare-only", action="store_true")
    cli.add_argument("--limit", type=int, default=40, choices=range(1, 41), metavar="1..40",
                     help="Stop after this many total responses, including completed calls.")
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    lock = os.open(args.out, os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(args)
    finally:
        os.close(lock)


if __name__ == "__main__":
    main()
