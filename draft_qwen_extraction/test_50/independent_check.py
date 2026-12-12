"""Read-only independent replay of Qwen test scoring and its paired intervals."""
import argparse
import csv
import gzip
import hashlib
import json
import math
import sqlite3
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
METHODS = ("qwen", "tfidf", "minilm")
BASELINES = METHODS[1:]


def require(ok, field):
    if not ok:
        raise ValueError(f"Mismatch: {field}")


def near(value, expected, field):
    require(math.isclose(float(value), float(expected), abs_tol=1e-8, rel_tol=1e-11), field)


def jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def page_items(source):
    """Independently render the frozen pre/post body items and all table rows."""
    ids, text = [], []
    for i, s in enumerate(source["pre_text"] + source["post_text"]):
        ids.append(f"text_{i}")
        text.append(s)
    header = source["table"][0]
    for i, row in enumerate(source["table"]):
        require(len(row) == len(header), source["id"] + "/row width")
        parts = [header[0]] if header[0] else []
        for column in range(1, len(header)):
            parts.extend(("the", row[0], "of", header[column], "is", row[column], ";"))
        ids.append(f"table_{i}")
        text.append(" ".join(" ".join(parts).split()))
    return [{"number": i + 1, "id": key, "text": text[i]} for i, key in enumerate(ids)]


def decode(reply, n, k):
    if reply["status"] != "ok" or reply.get("done_reason") != "stop":
        return None
    try:
        selected = json.loads(reply["content"])
    except (ValueError, TypeError):
        return None
    if type(selected) is not list or len(selected) != k:
        return None
    if any(type(i) is not int or not 1 <= i <= n for i in selected):
        return None
    return selected if len(set(selected)) == k else None


def cluster_replay(labels, binary, reported):
    """Aggregate signed wins by cluster and divide by the repeated question count."""
    cluster_names = sorted(set(labels))
    require(len(cluster_names) == reported["clusters"], "cluster count")
    offsets = {name: i for i, name in enumerate(cluster_names)}
    grouped = np.zeros((len(offsets), 6), dtype=np.int64)
    for name, (q, t, m) in zip(labels, binary):
        grouped[offsets[name]] += (1, q, t, m, int(q) - int(t), int(q) - int(m))

    groups = len(cluster_names)
    probs = np.full(groups, 1 / groups)
    rng = np.random.Generator(np.random.PCG64(508))
    reps = []
    for start in range(0, 100_000, 317):
        counts = rng.multinomial(groups, probs, size=min(317, 100_000 - start))
        sums = counts @ grouped
        reps.append(100.0 * sums[:, 1:] / sums[:, [0]])
    values = np.concatenate(reps)
    limits = np.percentile(values, [2.5, 97.5, 1.25, 98.75], axis=0)
    names = ("lower95_pp", "upper95_pp", "lower97_5_pp", "upper97_5_pp")
    for i, method in enumerate(METHODS):
        stats = reported["methods"][method]
        near(stats["coverage_pct"], 100 * grouped[:, i + 1].sum() / grouped[:, 0].sum(), method + "/point")
        near(stats["lower95_pct"], limits[0, i], method + "/lower interval")
        near(stats["upper95_pct"], limits[1, i], method + "/upper interval")
        near(stats["se_pp"], np.std(values[:, i], ddof=1), method + "/SE")
    for i, base in enumerate(BASELINES, start=3):
        ci = reported["paired_differences"][base]
        for key, expected in zip(names, limits[:, i]):
            near(ci[key], expected, f"{base}/{key}")
        near(ci["se_pp"], np.std(values[:, i], ddof=1), base + "/bootstrap SE")
        near(ci["point_pp"], 100 * grouped[:, i + 1].sum() / grouped[:, 0].sum(), base + "/diff")


def check(folder):
    rank_path = ROOT / "verification/final_runs/test/rankings.jsonl.gz"
    data_path = ROOT / "test.json"
    run = json.loads(rank_path.with_name("run.json").read_bytes())
    require(file_sha(rank_path) == run["rankings_sha256"], "rank archive SHA-256")
    require(file_sha(data_path) == run["split_sha256"], "test data SHA-256")
    sources = json.loads(data_path.read_bytes())
    archive = {r["id"]: r for r in map(json.loads, gzip.decompress(rank_path.read_bytes()).splitlines())}
    inputs = jsonl(folder / "inputs.jsonl")
    outputs = jsonl(folder / "outputs.jsonl")
    protocol = json.loads((folder / "freeze.json").read_bytes())
    require(file_sha(folder / "freeze.json") == (folder / "freeze.sha256").read_text().strip(), "freeze receipt")
    require(file_sha(folder / "inputs.jsonl") == protocol["inputs_sha256"], "frozen input receipt")
    for source, expected_sha in protocol["sources_sha256"].items():
        require(file_sha(ROOT / source) == expected_sha, "frozen source " + source)
    require(protocol["test_sha256"] == run["split_sha256"] and
            protocol["rankings_sha256"] == run["rankings_sha256"], "test and rank freeze")
    frozen_at = datetime.fromisoformat(protocol["frozen_utc"])
    db = sqlite3.connect((folder / "attempts.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
    try:
        ledger = {qid: (start, json.loads(response)) for qid, start, response in
                  db.execute("SELECT qid, started, response FROM attempts")}
    finally:
        db.close()
    excerpts = jsonl(folder / "qwen_excerpts.jsonl")
    with (folder / "per_question.csv").open(encoding="utf-8", newline="") as f:
        table = list(csv.DictReader(f))
    results = json.loads((folder / "results.json").read_bytes())
    require(all(len(x) == 1147 for x in [sources, archive, inputs, outputs, excerpts, table, ledger]), "1,147 rows")
    for name in ("inputs.jsonl", "outputs.jsonl"):
        require(results["source_sha256"][name] == file_sha(folder / name), "scoring receipt " + name)

    binary, valid_flags, labels, by_method, denominators = [], [], [], [], []
    for case, (raw, inp, out, ext, row) in enumerate(zip(sources, inputs, outputs, excerpts, table), 1):
        qid = raw["id"]
        require(all(x["id"] == qid and int(x["case"]) == case for x in (inp, out, row, ext)), qid + "/join")
        started, original = ledger[qid]
        require(original == out and started == out["started_utc"], qid + "/first-attempt ledger")
        require(datetime.fromisoformat(started) >= frozen_at, qid + "/frozen before dispatch")
        page = page_items(raw)
        require(inp["items"] == page and inp["question"] == raw["qa"]["question"], qid + "/input")
        n, k = len(page), len(page) // 2
        require(inp["k"] == k and int(row["k"]) == k, qid + "/k")
        meta = out["ollama"]
        if meta:
            require(meta.get("message", {}).get("content", "") == out["content"], qid + "/raw reply")
            for key in ("done_reason", "prompt_eval_count", "eval_count"):
                require(meta.get(key) == out.get(key), qid + "/raw " + key)
            if meta.get("model") != protocol["model"]["model"] or meta.get("done") is not True:
                expected_status = "request_error"
            elif meta.get("prompt_eval_count") != inp["expected_prompt_tokens"]:
                expected_status = "context_mismatch"
            else:
                expected_status = "ok"
            require(out["status"] == expected_status, qid + "/status from raw reply")
        else:
            require(out["status"] in {"interrupted", "request_error"} and out["error"], qid + "/missing reply")
        require(inp["context"] == out["context"] and
                inp["expected_prompt_tokens"] + protocol["options"]["num_predict"] <= out["context"], qid + "/context")
        nums = decode(out, n, k)
        valid = nums is not None
        require(ext["valid"] == valid and (row["qwen_valid"] == "True") == valid, qid + "/validity")
        expected_excerpt = [page[i - 1] for i in nums] if valid else None
        require(ext["items"] == expected_excerpt, qid + "/ordered original text")
        keys = [r["id"] for r in page]
        ranks = archive[qid]
        gold = set(raw["qa"]["gold_inds"])
        require(keys == ranks["keys"] and gold == {keys[i] for i in ranks["gold"]}, qid + "/gold")
        require(raw["filename"] == ranks["page"], qid + "/source page")
        chosen = {"qwen": {keys[i - 1] for i in (nums or [])}}
        for name in BASELINES:
            perm = ranks["order"][name]
            require(sorted(perm) == list(range(n)), qid + "/" + name + " permutation")
            chosen[name] = {keys[i] for i in perm[:k]}
        hits = {name: chosen[name] & gold for name in METHODS}
        row_binary = [hits[name] == gold for name in METHODS]
        for name, flag in zip(METHODS, row_binary):
            require((row[name + "_complete"] == "True") == flag, qid + "/" + name + " complete")
            require(int(row[name + "_found_n"]) == len(hits[name]), qid + "/" + name + " count")
            if valid or name != "qwen":
                require(set(row[name + "_found_ids"].split()) == hits[name], qid + "/" + name + " kept")
                require(set(row[name + "_missed_ids"].split()) == gold - hits[name], qid + "/" + name + " missed")
        for i, name in enumerate(BASELINES, 1):
            require(int(row["qwen_minus_" + name]) == int(row_binary[0]) - int(row_binary[i]), qid + "/outcome")
            if valid:
                require(set(row["qwen_only_vs_" + name].split()) == hits["qwen"] - hits[name], qid + "/gains")
                require(set(row[name + "_only_vs_qwen"].split()) == hits[name] - hits["qwen"], qid + "/losses")
        binary.append(row_binary)
        valid_flags.append(valid)
        by_method.append([len(hits[name]) for name in METHODS])
        denominators.append(len(gold))
        parts = raw["filename"].split("/")
        labels.append(("/".join(parts[:2]), parts[0]))

    complete = np.array(binary, dtype=int)
    hits = np.array(by_method)
    valid = np.array(valid_flags)
    proofs = results["all_queries_end_to_end"]
    require(int(valid.sum()) == results["valid"] and len(valid) - int(valid.sum()) == results["invalid"],
            "valid/invalid totals")
    require(Counter(o["status"] for o in outputs) == results["statuses"], "service statuses")
    require(dict(Counter(str(o["context"]) for o in outputs)) == protocol["context_distribution"],
            "preflight context counts")
    timed = sorted(o["elapsed_seconds"] for o in outputs if o["elapsed_seconds"] is not None)
    require(len(timed) == results["latency"]["timed_requests"], "timed requests")
    if timed:
        for key, elapsed in [("total_seconds", sum(timed)), ("mean_seconds", np.mean(timed)),
                             ("median_seconds", np.median(timed)), ("min_seconds", timed[0]),
                             ("max_seconds", timed[-1]), ("p95_nearest_rank_seconds", timed[math.ceil(.95*len(timed))-1])]:
            near(results["latency"][key], elapsed, key)
    for key, keep in [("all_queries_end_to_end", np.ones(1147, bool)), ("valid_replies_only", valid)]:
        info = results[key]
        for j, name in enumerate(METHODS):
            method = info["methods"][name]
            require(method["complete"] == int(complete[keep, j].sum()), key + "/" + name + " complete total")
            require(method["found_evidence"] == int(hits[keep, j].sum()), key + "/" + name + " item total")
            require(method["total_evidence"] == int(np.array(denominators)[keep].sum()), key + "/denominator")
            require(method["cases"] == int(keep.sum()), key + "/sample size")
        for j, base in enumerate(BASELINES, 1):
            pair = info["paired_complete"][base]
            for label, q, b in [("qwen_only_complete", 1, 0), ("baseline_only_complete", 0, 1),
                                ("both_complete", 1, 1), ("neither_complete", 0, 0)]:
                require(pair[label] == np.count_nonzero(keep & (complete[:, 0] == q) & (complete[:, j] == b)),
                        key + "/" + base + "/" + label)
    archival_csv = ROOT / "verification/final_results/test/shared_budgets.csv"
    with archival_csv.open(encoding="utf-8", newline="") as f:
        controls = {r["first"]: int(r["complete"]) for r in csv.DictReader(f)
                    if r["kind"] == "coverage" and r["unit"] == "item" and r["budget"] == "50"}
    for j, base in enumerate(BASELINES, 1):
        require(controls[base] == complete[:, j].sum(), base + " versus official results")
    for j, level in enumerate(("annual_report", "company")):
        cluster_replay([label[j] for label in labels], complete, proofs["cluster_intervals"][level])
    print(f"Verified 1,147 full-page records, {int(valid.sum())} valid Qwen selections, "
          f"and all paired percentile intervals (seed 508, 100,000 draws per level).")
    print("Complete questions for Qwen, TF-IDF, MiniLM:", *complete.sum(axis=0))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--folder", type=Path, default=HERE)
    check(cli.parse_args().folder)
