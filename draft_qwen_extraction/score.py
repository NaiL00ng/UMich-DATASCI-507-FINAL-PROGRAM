"""Score the saved full-page selection experiment on the 20 previous development cases."""
import argparse
import csv
import gzip
import json
import math
import statistics
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASELINES = ("tfidf", "minilm")
METHODS = ("qwen", *BASELINES)


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checked_selection(output, n, k):
    """Inspect the original reply; invalid selections are never deduplicated or repaired."""
    issues = []
    if output["done_reason"] != "stop":
        issues.append("finish=" + str(output["done_reason"]))
    try:
        values = json.loads(output["content"])
    except (TypeError, ValueError):
        return None, None, issues + ["invalid_json"]
    if not isinstance(values, list):
        return None, None, issues + ["not_array"]
    count = len(values)
    if count != k:
        issues.append("wrong_count")
    if not all(type(i) is int for i in values):
        issues.append("noninteger_id")
    else:
        if len(set(values)) != count:
            issues.append("duplicate_id")
        if any(i < 1 or i > n for i in values):
            issues.append("id_out_of_range")
    return (None if issues else values), count, issues


def fmt_ids(ids, page_keys):
    return " ".join(key for key in page_keys if key in ids)


def score_cases(folder):
    prior = read_jsonl(ROOT / "llm_pilot/dev_qwen35_9b/inputs.jsonl")
    previous = {(r["case"], r["method"]): r for r in prior}
    require(len(prior) == len(previous) == 40, "Expected 40 unique prior excerpts")
    dev = {r["id"]: r for r in json.loads((ROOT / "dev.json").read_bytes())}
    with gzip.open(ROOT / "verification/final_runs/dev/rankings.jsonl.gz", "rt",
                   encoding="utf-8") as stream:
        ranks = {r["id"]: r for r in map(json.loads, stream)}
    inputs = read_jsonl(folder / "inputs.jsonl")
    outputs = read_jsonl(folder / "outputs.jsonl")
    cases = [(r["case"], r["id"]) for r in inputs]
    require([case for case, _ in cases] == list(range(1, 21)), "Expected the 20 cases in order")
    require(cases == [(r["case"], r["id"]) for r in outputs], "Response case ID/order mismatch")
    rows, excerpts = [], []
    for inp, out in zip(inputs, outputs):
        case, qid, k = inp["case"], inp["id"], inp["k"]
        rank = ranks[qid]
        qa = dev[qid]["qa"]
        keys = rank["keys"]
        n = len(keys)
        items = {item["number"]: item for item in inp["items"]}
        numbers = {number: item["id"] for number, item in items.items()}
        require(set(numbers) == set(range(1, n + 1)) and len(inp["items"]) == n
                and set(numbers.values()) == set(keys), f"Candidate mismatch for {qid}")
        require(k == n // 2 and inp["question"] == qa["question"], f"Budget/question mismatch for {qid}")
        evidence = set(qa["gold_inds"])
        require(evidence and evidence == {keys[i] for i in rank["gold"]}, f"Evidence mismatch for {qid}")
        nums, count, issues = checked_selection(out, n, k)
        valid = nums is not None
        excerpts.append(dict(case=case, id=qid, question=qa["question"], k=k, valid=valid,
                             issues=issues, items=[items[i] for i in nums] if valid else None))
        selected = {"qwen": {numbers[i] for i in nums} if valid else set()}
        for label in BASELINES:
            baseline = [keys[i] for i in rank["order"][label][:k]]
            old = previous[case, label]
            require(old["id"] == qid and old["question"] == qa["question"]
                    and baseline == [item["id"] for item in old["items"]],
                    f"Prior {label} excerpt mismatch for {qid}")
            selected[label] = set(baseline)
        row = dict(case=case, id=qid, question=qa["question"], page_items=n, k=k,
                   evidence_n=len(evidence), evidence_ids=fmt_ids(evidence, keys),
                   qwen_valid=valid, qwen_issues=" ".join(issues), qwen_returned_count=count,
                   qwen_done_reason=out["done_reason"], qwen_seconds=out["elapsed_seconds"],
                   qwen_prompt_tokens=out["prompt_eval_count"], qwen_output_tokens=out["eval_count"])
        found = {label: ids & evidence for label, ids in selected.items()}
        for label, ids in found.items():
            available = valid or label != "qwen"
            row[f"{label}_found_ids"] = fmt_ids(ids, keys) if available else None
            row[f"{label}_missed_ids"] = fmt_ids(evidence - ids, keys) if available else None
            row[f"{label}_found_n"] = len(ids)
            row[f"{label}_recall"] = len(ids) / len(evidence)
            row[f"{label}_complete"] = ids == evidence
        for label in BASELINES:
            row[f"qwen_only_vs_{label}"] = fmt_ids(found["qwen"] - found[label], keys) if valid else None
            row[f"{label}_only_vs_qwen"] = fmt_ids(found[label] - found["qwen"], keys) if valid else None
        rows.append(row)
    return rows, excerpts


def coverage(rows, method):
    n = len(rows)
    found = sum(r[f"{method}_found_n"] for r in rows)
    evidence = sum(r["evidence_n"] for r in rows)
    complete = sum(r[f"{method}_complete"] for r in rows)
    return dict(cases=n, complete=complete, complete_rate=complete / n if n else None,
                found_evidence=found, total_evidence=evidence,
                micro_recall=found/evidence if evidence else None,
                macro_recall=statistics.mean(r[f"{method}_recall"] for r in rows) if n else None)


def paired(rows, other):
    wins = [r["case"] for r in rows if r["qwen_complete"] and not r[f"{other}_complete"]]
    losses = [r["case"] for r in rows if not r["qwen_complete"] and r[f"{other}_complete"]]
    both = [r["case"] for r in rows if r["qwen_complete"] and r[f"{other}_complete"]]
    neither = [r["case"] for r in rows if not r["qwen_complete"] and not r[f"{other}_complete"]]
    return dict(cases=len(rows), qwen_only_complete=wins, baseline_only_complete=losses,
                both_complete=both, neither_complete=neither, ties=len(both) + len(neither),
                difference_percentage_points=100*(len(wins)-len(losses))/len(rows) if rows else None)


def summarize(rows):
    valid = [r for r in rows if r["qwen_valid"]]
    times = sorted(r["qwen_seconds"] for r in rows)
    issues = Counter(problem for r in rows for problem in r["qwen_issues"].split())
    summary = dict(cases=len(rows), valid=len(valid), invalid_cases=[r["case"] for r in rows if not r["qwen_valid"]],
                   validity_issue_counts=dict(issues), latency_seconds=dict(
                       total=sum(times), minimum=min(times), median=statistics.median(times),
                       mean=statistics.mean(times), p95_nearest_rank=times[math.ceil(.95 * len(times))-1],
                       maximum=max(times)))
    for key, sample in (("all_queries_end_to_end", rows), ("valid_replies_only", valid)):
        summary[key] = {"methods": {method: coverage(sample, method) for method in METHODS},
                        "paired_complete": {other: paired(sample, other) for other in BASELINES}}
    return summary


def case_table(rows):
    lines = ["# Results for the 20 development questions", "",
             "Each method's column shows how many items it retained out of all items the FinQA annotators "
             "marked as evidence for that question. Complete coverage requires every marked item. "
             "The comparison columns show only marked items. A plus sign (+) identifies items only Qwen retained, "
             "and a minus sign (−) identifies items only the baseline retained. “Same” means both methods retained "
             "exactly the same marked items. Invalid replies score zero in the end-to-end analysis and preclude "
             "item-level comparisons.", "",
             "| Case | Development question | Page items / budget | Qwen IDs | Qwen | TF-IDF | MiniLM | Qwen vs. TF-IDF | Qwen vs. MiniLM | Qwen time (s) |",
             "|---:|---|---:|---|---:|---:|---:|---|---|---:|"]
    for r in rows:
        cells = [f'{r["case"]:02}', r['id'], f'{r["page_items"]} / {r["k"]}',
                 "Valid" if r["qwen_valid"] else r["qwen_issues"]]
        for m in METHODS:
            cells.append(f'{r[m+"_found_n"]}/{r["evidence_n"]}' if m != "qwen" or r["qwen_valid"] else "Invalid")
        for m in BASELINES:
            if not r["qwen_valid"]:
                cells.append("Not comparable")
                continue
            gains = r[f"qwen_only_vs_{m}"]
            losses = r[f"{m}_only_vs_qwen"]
            cells.append(", ".join(s for s in (f"+ {gains}" if gains else "", f"− {losses}" if losses else "") if s) or "Same")
        cells.append(f'{r["qwen_seconds"]:.2f}')
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=HERE, help="Directory containing saved inputs and outputs")
    folder = parser.parse_args().folder
    rows, excerpts = score_cases(folder)
    with (folder / "qwen_excerpts.jsonl").open("w", encoding="utf-8") as stream:
        for excerpt in excerpts:
            stream.write(json.dumps(excerpt, ensure_ascii=False) + "\n")
    with (folder / "case_comparison.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (folder / "summary.json").write_text(json.dumps(summarize(rows), ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf-8")
    (folder / "case_comparison.md").write_text(case_table(rows), encoding="utf-8")
    print(f'Scored {len(rows)} paired cases, {sum(r["qwen_valid"] for r in rows)} valid replies.')


if __name__ == "__main__":
    main()
