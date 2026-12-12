"""Score archived first attempts on all FinQA test questions. No model is called."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from draft_qwen_extraction import score as dev
from llm_pilot.run_dev import write_atomic
from verification.evidence_audit import make_page
from verification.paired_bootstrap import _draw_weights, _filing_groups

N = 1147
SEED = 508
DRAWS = 100_000
METHODS = dev.METHODS
BASELINES = dev.BASELINES


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_sources():
    directory = ROOT / "verification/final_results"
    manifest = json.loads((directory / "test_manifest.json").read_bytes())
    archive = ROOT / "verification/final_runs/test/rankings.jsonl.gz"
    data = ROOT / "test.json"
    reference = directory / "test/shared_budgets.csv"
    for path, expected in [
        (data, manifest["test_data_sha256"]),
        (archive, manifest["archive_sha256"][str(archive.relative_to(ROOT))]),
        (reference, manifest["archived_output_sha256"][str(reference.relative_to(ROOT))]),
    ]:
        dev.require(digest(path) == expected, f"Frozen source changed: {path.name}")
    entries = json.loads(data.read_bytes())
    with gzip.open(archive, "rt", encoding="utf-8") as f:
        rankings = {r["id"]: r for r in map(json.loads, f)}
    with reference.open(newline="", encoding="utf-8") as f:
        baselines = {r["first"]: r for r in csv.DictReader(f) if r["kind"] == "coverage"
                     and r["first"] in BASELINES and r["budget"] == "50" and r["unit"] == "item"}
    dev.require(len(rankings) == N == len(entries) == len({e["id"] for e in entries})
                and set(baselines) == set(BASELINES), "Unexpected frozen test cohort")
    return entries, rankings, baselines


def score_case(entry, ranking, inp, out):
    qid = entry["id"]
    keys = ranking["keys"]
    n = len(keys)
    k = n // 2
    items = inp["items"]
    question = entry["qa"]["question"]
    page = entry["filename"]
    report, _ = page.rsplit("/", 1)
    company, _ = report.split("/")
    evidence = set(entry["qa"]["gold_inds"])
    reconstructed = make_page(entry)
    dev.require(evidence and evidence == {keys[i] for i in ranking["gold"]}, f"{qid}: evidence")
    dev.require(page == ranking["page"] and report == ranking["filing"], f"{qid}: cluster ID")
    dev.require(inp["k"] == k and inp["question"] == question, f"{qid}: question/budget")
    dev.require(list(reconstructed) == keys and len(items) == n and all(
        item["number"] == i and item["id"] == key and item["text"] == reconstructed[key]
        for i, (item, key) in enumerate(zip(items, keys), start=1)), f"{qid}: numbered source items")

    status = out["status"]
    dev.require(status in {"ok", "context_mismatch", "request_error", "interrupted"}
                and out["context"] == inp["context"], f"{qid}: recorded run status/context")
    if status == "ok":
        raw = out["ollama"]
        dev.require(raw["model"] == "qwen3.5:9b" and raw["done"]
                    and raw["prompt_eval_count"] == out["prompt_eval_count"] == inp["expected_prompt_tokens"]
                    and raw["message"]["content"] == out["content"] and raw["done_reason"] == out["done_reason"],
                    f"{qid}: response fields differ from raw Ollama result or frozen input")
        numbers, count, issues = dev.checked_selection(out, n, k)
    else:
        numbers, count, issues = None, None, [status]
    valid = numbers is not None
    chosen = [items[i-1] for i in numbers] if valid else None
    excerpt = dict(case=inp["case"], id=qid, question=question, k=k, valid=valid, issues=issues, items=chosen)
    row = dict(case=inp["case"], id=qid, question=question, page=page, annual_report=report,
               company=company, page_items=n, k=k, evidence_n=len(evidence),
               evidence_ids=dev.fmt_ids(evidence, keys), qwen_valid=valid, qwen_issues=" ".join(issues),
               qwen_status=status, qwen_returned_count=count, qwen_done_reason=out.get("done_reason"),
               qwen_seconds=out.get("elapsed_seconds"), qwen_context=out.get("context"),
               qwen_prompt_tokens=out.get("prompt_eval_count"), qwen_output_tokens=out.get("eval_count"))
    found = {"qwen": {item["id"] for item in (chosen or [])} & evidence}
    for name in BASELINES:
        order = ranking["order"][name]
        dev.require(len(order) == n and set(order) == set(range(n)), f"{qid}: {name} rank permutation")
        found[name] = {keys[i] for i in order[:k]} & evidence
    for name, hits in found.items():
        available = valid or name != "qwen"
        row[f"{name}_found_ids"] = dev.fmt_ids(hits, keys) if available else None
        row[f"{name}_missed_ids"] = dev.fmt_ids(evidence - hits, keys) if available else None
        row[f"{name}_found_n"] = len(hits)
        row[f"{name}_recall"] = len(hits) / len(evidence)
        row[f"{name}_complete"] = hits == evidence
    for name in BASELINES:
        row[f"qwen_only_vs_{name}"] = dev.fmt_ids(found["qwen"] - found[name], keys) if valid else None
        row[f"{name}_only_vs_qwen"] = dev.fmt_ids(found[name] - found["qwen"], keys) if valid else None
        row[f"qwen_minus_{name}"] = int(row["qwen_complete"]) - int(row[f"{name}_complete"])
    return row, excerpt


def paired_counts(rows, baseline):
    counts = Counter((r["qwen_complete"], r[f"{baseline}_complete"]) for r in rows)
    wins, losses = counts[True, False], counts[False, True]
    return dict(qwen_only_complete=wins, baseline_only_complete=losses,
                both_complete=counts[True, True], neither_complete=counts[False, False],
                difference_percentage_points=100*(wins-losses)/len(rows) if rows else None)


def descriptives(rows):
    return dict(questions=len(rows), methods={name: dev.coverage(rows, name) for name in METHODS},
                paired_complete={name: paired_counts(rows, name) for name in BASELINES})


def cluster_intervals(rows, level, *, draws=DRAWS, seed=SEED):
    groups, sizes = _filing_groups([r[level] for r in rows], draws)
    successes = np.asarray([[r[f"{m}_complete"] for m in METHODS] for r in rows], dtype=np.int64)
    # Form integer difference scores before taking percentiles. Each question keeps equal weight.
    values = np.column_stack((successes, successes[:, :1] - successes[:, 1:]))
    grouped = np.zeros((len(sizes), values.shape[1]), dtype=np.int64)
    np.add.at(grouped, groups, values)
    reps = np.empty((draws, values.shape[1]))
    for batch, weights in _draw_weights(len(sizes), draws, seed):
        reps[batch] = 100 * (weights @ grouped) / (weights @ sizes)[:, None]
    low975, low95, high95, high975 = np.percentile(reps, [1.25, 2.5, 97.5, 98.75], axis=0)
    ses = np.std(reps, axis=0, ddof=1)
    points = 100 * values.mean(axis=0)
    methods, gaps = {}, {}
    for i, name in enumerate(METHODS):
        methods[name] = dict(coverage_pct=float(points[i]), lower95_pct=float(low95[i]),
                             upper95_pct=float(high95[i]), se_pp=float(ses[i]))
    for i, name in enumerate(BASELINES, start=len(METHODS)):
        gaps[name] = dict(point_pp=float(points[i]), lower95_pp=float(low95[i]), upper95_pp=float(high95[i]),
                          lower97_5_pp=float(low975[i]), upper97_5_pp=float(high975[i]), se_pp=float(ses[i]))
    return dict(clusters=len(sizes), methods=methods, paired_differences=gaps)


def verify_baselines(results, reference):
    full = results["all_queries_end_to_end"]
    for name, frozen in reference.items():
        single = full["methods"][name]
        dev.require(single["cases"] == int(frozen["questions"]) and single["complete"] == int(frozen["complete"]),
                    f"Mismatch in frozen {name} complete count")
        for level, archived in [("annual_report", "filing"), ("company", "company")]:
            b = full["cluster_intervals"][level]["methods"][name]
            for actual, old in [("lower95_pct", "low_"+archived), ("upper95_pct", "high_"+archived),
                                ("se_pp", "se_"+archived)]:
                dev.require(math.isclose(b[actual], float(frozen[old]), abs_tol=1e-8),
                            f"Mismatch in frozen {name} {level} {actual}")


def summarize(rows):
    valid = [r for r in rows if r["qwen_valid"]]
    full = descriptives(rows)
    full["cluster_intervals"] = {level: cluster_intervals(rows, level) for level in ("annual_report", "company")}
    times = sorted(r["qwen_seconds"] for r in rows if r["qwen_seconds"] is not None)
    latency = dict(timed_requests=len(times), total_seconds=sum(times))
    if times:
        latency.update(mean_seconds=statistics.mean(times), median_seconds=statistics.median(times),
                       min_seconds=times[0], max_seconds=times[-1],
                       p95_nearest_rank_seconds=times[math.ceil(0.95*len(times)) - 1])
    invalid = [r for r in rows if not r["qwen_valid"]]
    return dict(questions=len(rows), valid=len(valid), invalid=len(invalid),
                statuses=dict(Counter(r["qwen_status"] for r in rows)),
                validity_issue_counts=dict(Counter(issue for r in invalid for issue in r["qwen_issues"].split())),
                context_counts=dict(Counter(str(r["qwen_context"]) for r in rows)),
                latency=latency, all_queries_end_to_end=full, valid_replies_only=descriptives(valid),
                bootstrap=dict(draws=DRAWS, seed=SEED, generator="PCG64", batch_size=512,
                               percentiles=[1.25, 2.5, 97.5, 98.75], quantile_method="linear"))


def score(folder):
    freeze = json.loads((folder/"freeze.json").read_bytes())
    dev.require(digest(folder/"freeze.json") == (folder/"freeze.sha256").read_text().strip()
                and digest(folder/"inputs.jsonl") == freeze["inputs_sha256"], "Frozen test inputs changed")
    inputs, outputs = (dev.read_jsonl(folder/name) for name in ("inputs.jsonl", "outputs.jsonl"))
    entries, rankings, reference = frozen_sources()
    dev.require(len(inputs) == N == len(outputs), "Full scoring requires 1,147 inputs and first attempts")
    rows, excerpts = [], []
    for case, (entry, inp, out) in enumerate(zip(entries, inputs, outputs), start=1):
        dev.require(inp["case"] == out["case"] == case and inp["id"] == out["id"] == entry["id"],
                    f"ID or sequence mismatch at position {case}")
        row, excerpt = score_case(entry, rankings[entry["id"]], inp, out)
        rows.append(row)
        excerpts.append(excerpt)
    result = summarize(rows)
    verify_baselines(result, reference)
    result["source_sha256"] = {name: digest(folder/name) for name in ("freeze.json", "inputs.jsonl", "outputs.jsonl")}
    result["numpy_version"] = np.__version__
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    write_atomic(folder/"per_question.csv", buffer.getvalue())
    write_atomic(folder/"qwen_excerpts.jsonl", "".join(json.dumps(r, ensure_ascii=False)+"\n" for r in excerpts))
    write_atomic(folder/"results.json", json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)+"\n")
    print(f"Scored {N} test questions, {len(rows)-result['invalid']} valid first replies.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=HERE)
    score(parser.parse_args().folder)
