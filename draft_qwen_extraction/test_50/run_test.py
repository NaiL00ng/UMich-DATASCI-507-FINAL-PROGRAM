"""Freeze, then run one local Qwen selection per FinQA test question."""
import argparse
import fcntl
import gzip
import json
import os
import sqlite3
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from tokenizers import Tokenizer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from draft_qwen_extraction import run_selection as dev
from llm_pilot import run_dev as local

TOKENIZER = "5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42"
SPLIT = "831dbfb2e785dbc227f895ce3f24046433467aec67b09db2bd6ac7692a8a30dc"
RANKS = "08cc92bc5a491d40398a9bfc6e99e3c637ea01d63e7eac5b4062cb36832637aa"
CHAT_TOKENS = 17  # Verified against the pilot's 20 original Ollama responses before freezing.
REPS, SEED = 100_000, 508


def now():
    return datetime.now(timezone.utc).isoformat()


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def digest(path):
    return local.sha(path.read_bytes())


def code_hashes():
    paths = [Path(__file__).resolve(), Path(dev.__file__), Path(local.__file__),
             ROOT / "verification/evidence_audit.py"]
    return {str(p.relative_to(ROOT)): digest(p) for p in paths}


def tokenizer():
    p = Path.home() / ".ollama/models/blobs" / ("sha256-" + TOKENIZER)
    if digest(p) != TOKENIZER:
        raise ValueError("Unexpected Qwen tokenizer")
    tok = Tokenizer.from_file(str(p))
    tok.no_truncation()
    tok.no_padding()
    return tok


def freeze():
    if (HERE / "freeze.json").exists():
        raise ValueError("Protocol already frozen. Use run to resume.")
    if (HERE / "attempts.sqlite").exists():
        raise ValueError("Refusing to freeze after a test attempt")
    tok = tokenizer()
    count = lambda s: len(tok.encode(s, add_special_tokens=False).ids)
    system_length = count(dev.SYSTEM)
    raw_length = lambda row: system_length + count(dev.user_message(row))
    pilot_inputs = list(map(json.loads, (HERE.parent / "inputs.jsonl").read_bytes().splitlines()))
    pilot_outputs = list(map(json.loads, (HERE.parent / "outputs.jsonl").read_bytes().splitlines()))
    if len(pilot_inputs) != 20 or len(pilot_outputs) != 20 or not all(
            i["id"] == o["id"] and raw_length(i) + CHAT_TOKENS == o["prompt_eval_count"]
            for i, o in zip(pilot_inputs, pilot_outputs)):
        raise ValueError("Could not verify template overhead on the archived development prompts")
    split = ROOT / "test.json"
    archive = ROOT / "verification/final_runs/test/rankings.jsonl.gz"
    if digest(split) != SPLIT or digest(archive) != RANKS:
        raise ValueError("Input hashes do not match the official frozen test run")
    keys = {r["id"]: r["keys"] for r in map(json.loads, gzip.decompress(archive.read_bytes()).splitlines())}
    inputs = []
    for case, entry in enumerate(json.loads(split.read_bytes()), 1):
        items = local.make_page(entry)
        if list(items) != keys[entry["id"]]:
            raise ValueError(f"Unexpected candidate order: {entry['id']}")
        row = dict(case=case, id=entry["id"], question=entry["qa"]["question"], k=len(items)//2,
                   items=[dict(number=i, id=key, text=text)
                          for i, (key, text) in enumerate(items.items(), 1)])
        body = raw_length(row)
        required = body + 64 + dev.OPTIONS["num_predict"]
        context = dev.OPTIONS["num_ctx"]
        while context < required:
            context *= 2
        row.update(expected_prompt_tokens=body + CHAT_TOKENS, context=context)
        inputs.append(row)
    if len(keys) != 1147 or len(inputs) != 1147 or len({i["id"] for i in inputs}) != 1147:
        raise ValueError("Unexpected test population")
    text = local.jsonl(inputs)
    local.keep_identical(HERE / "inputs.jsonl", text)
    model = local.check_model()
    protocol = dict(split="test", questions=1147, frozen_utc=now(), model=model,
        context_distribution=Counter(row["context"] for row in inputs), system=dev.SYSTEM,
        options=dev.OPTIONS, think=False, stream=False, format="Same JSON schema as the pilot, generated separately for n and k.",
        prompt_template="Question: {question}\nSelect {k} of {n} items.\nItems:\n" + "[{number}] {text} (one per line)",
        order="Test JSON order; one-based canonical pre-text, post-text, then table rows including header.",
        item_budget="Exactly floor(n/2) distinct one-based integers, most relevant first.",
        context_rule="Tokenize full system and user strings without padding/truncation. Reserve 64 chat tokens and 512 output. "
                     "Use smallest power of two >=4096 fitting the total. All items sent in one request. "
                     "Check returned prompt count equals separately tokenized inputs + 17 (verified on all 20 pilot calls).",
        invalid="One attempt, no repair or resampling. Require the matching model, done, normal stop, full expected prompt, "
                "JSON array of exactly k different integers in [1,n]. Nonconforming or unavailable selection counts as zero "
                "in all-question coverage. Additionally describe valid-only results on identical paired rows.",
        resume_rule="Durably record before dispatch. A started request without a persisted reply is counted interrupted and never resent.",
        analysis="Primary: complete strict annotated-ID coverage, question-weighted; paired Qwen minus each archived baseline at 50%. "
                 "Sorted annual reports resampled with replacement, all their questions together; repeat with company clusters. "
                 "Use a fresh NumPy PCG64(508) for each grouping, 100000 multinomial draws; pair methods within each draw. "
                 "Percentile 95% intervals plus 97.5% intervals per contrast (Bonferroni family of two within each grouping).",
        inference_scope="Additional benchmark evaluation designed after the published baseline results and development pilot.",
        test_sha256=SPLIT, rankings_sha256=RANKS, tokenizer_sha256=TOKENIZER, inputs_sha256=local.sha(text.encode()),
        sources_sha256=code_hashes(), dev_protocol_sha256=digest(HERE.parent / "protocol.json"))
    frozen = dump(protocol)
    local.keep_identical(HERE / "freeze.json", frozen)
    local.keep_identical(HERE / "freeze.sha256", local.sha(frozen.encode()) + "\n")
    print("FROZEN", local.sha(frozen.encode()), dict(protocol["context_distribution"]), flush=True)


def record(row, started, status, elapsed=None, reply=None, error=None):
    response = reply or {}
    return dict(case=row["case"], id=row["id"], context=row["context"], started_utc=started,
                status=status, error=error, elapsed_seconds=elapsed,
                content=response.get("message", {}).get("content", ""),
                done_reason=response.get("done_reason"), eval_count=response.get("eval_count"),
                prompt_eval_count=response.get("prompt_eval_count"), ollama=response)


def run():
    proto = json.loads((HERE / "freeze.json").read_bytes())
    if (digest(HERE / "freeze.json") != (HERE / "freeze.sha256").read_text().strip()
            or proto["sources_sha256"] != code_hashes() or digest(HERE / "inputs.jsonl") != proto["inputs_sha256"]):
        raise ValueError("Frozen sources or prompt inputs changed")
    rows = list(map(json.loads, (HERE / "inputs.jsonl").read_bytes().splitlines()))
    db = sqlite3.connect(HERE / "attempts.sqlite")
    db.execute("PRAGMA synchronous=FULL")
    db.execute("CREATE TABLE IF NOT EXISTS attempts (qid text PRIMARY KEY, started text NOT NULL, response text)")
    pending = db.execute("SELECT count(*) FROM attempts WHERE response IS NOT NULL").fetchone()[0]
    if pending < len(rows) and local.check_model() != proto["model"]:
        raise ValueError("Ollama version or local model changed since freeze")
    errors = 0
    for row in rows:
        qid = row["id"]
        prev = db.execute("SELECT started,response FROM attempts WHERE qid=?", (qid,)).fetchone()
        if prev and prev[1] is not None:
            continue
        if prev:
            result = record(row, prev[0], "interrupted", error="Previously started, response unavailable")
        else:
            started = now()
            args = dict(model=local.MODEL, format=dev.schema(row["k"], len(row["items"])),
                        options=dict(dev.OPTIONS, num_ctx=row["context"]), think=False, stream=False,
                        messages=[dict(role="system", content=dev.SYSTEM),
                                  dict(role="user", content=dev.user_message(row))])
            with db:
                db.execute("INSERT INTO attempts(qid,started) VALUES(?,?)", (qid, started))
            t = time.perf_counter()
            try:
                rep = local.api("chat", args)
            except (OSError, RuntimeError, ValueError) as exc:
                result = record(row, started, "request_error", time.perf_counter()-t, error=str(exc))
            else:
                status = "ok"
                if rep.get("model") != local.MODEL or not rep.get("done"):
                    status = "request_error"
                elif rep.get("prompt_eval_count") != row["expected_prompt_tokens"]:
                    status = "context_mismatch"
                result = record(row, started, status, time.perf_counter()-t, rep)
        with db:
            db.execute("UPDATE attempts SET response=? WHERE qid=?", (json.dumps(result, ensure_ascii=False), qid))
        errors = errors + 1 if result["status"] == "request_error" else 0
        if row["case"] % 25 == 0 or row["case"] == 1 or result["status"] != "ok":
            print(f"{now()} {row['case']}/1147  {result['status']}  {qid}", flush=True)
        if errors >= 3:
            raise RuntimeError("Three consecutive transport/model failures. Check service before resuming remaining questions.")
    completed = dict(db.execute("SELECT qid,response FROM attempts"))
    if len(completed) != len(rows) or not all(completed.values()):
        raise ValueError("Incomplete attempt ledger")
    local.keep_identical(HERE / "outputs.jsonl", "".join(completed[row["id"]]+"\n" for row in rows))
    db.close()
    print("COMPLETE", len(completed), digest(HERE / "outputs.jsonl"), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze","run"))
    action = parser.parse_args().action
    lock = os.open(HERE, os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        (freeze if action == "freeze" else run)()
    finally:
        os.close(lock)
