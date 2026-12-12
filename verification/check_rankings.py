"""Offline train/dev cross-check of independently scored rankings before the freeze.

Run from the project root with python -m verification.check_rankings.
Read agreed comparison and audit rules from freeze_settings.json.
"""
import argparse
from bisect import bisect_right
from collections import Counter
import csv
import gzip
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from claude_review.freeze_checks import freeze_checks as reference
from verification.ranking_metrics import kept_share, measure, prefix_costs
from verification.audit_sampler import audit_frame, audit_sample
from verification.evidence_audit import exact_random
from verification.paired_bootstrap import budget_bootstrap, paired_bootstrap

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "claude_review" / "freeze_checks"
SETTINGS = json.loads((HERE / "freeze_settings.json").read_text(encoding="utf-8"))


def csv_records(path, keys):
    with path.open(newline="", encoding="utf-8") as f:
        result = {}
        for row in csv.DictReader(f):
            key = tuple(row[name] for name in keys)
            if key in result:
                raise ValueError(f"Duplicate {key} in {path}")
            result[key] = row
    return result


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def budget_summary(rows, metrics):
    result = {}
    for method in rows[0]["order"]:
        prefixes = [prefix_costs(row, method) for row in rows]
        result[method] = {}
        for unit in ("item", "token"):
            minimum = sorted(r[f"{method}_min_{unit}_budget"] for r in metrics)
            budgets = {str(t): minimum[(t * len(rows) + 99) // 100 - 1]
                       for t in SETTINGS["coverage_targets_pct"]}
            budget = budgets["90"]
            result[method][unit] = {
                "budgets_percent": budgets,
                "covered_at_shared_budgets": {
                    str(b): bisect_right(minimum, b) for b in SETTINGS["shared_budgets_pct"][unit]
                },
                "covered_at_90_budget": bisect_right(minimum, budget),
                "mean_token_pct_at_90_budget": float(np.mean([kept_share(p, unit, budget) for p in prefixes])),
            }
    return result


def development_thresholds(summary, metrics):
    """Include the uniform item's expected coverage, which has no realized ranking."""
    budgets = {
        name: {unit: values["budgets_percent"] for unit, values in units.items()}
        for name, units in summary.items()
    }
    expectation = [
        fsum(exact_random(r["n"], r["m"], b * r["n"] // 100) for r in metrics)
        for b in range(101)
    ]
    budgets["uniform_expected"] = {"item": {
        str(t): next(b for b, hits in enumerate(expectation) if 100 * hits >= t * len(metrics))
        for t in SETTINGS["coverage_targets_pct"]
    }}
    return budgets


def compare(name, expected, actual, errors):
    """Keep every mismatched key and field, including missing and extra IDs."""
    for key in sorted(expected.keys() | actual.keys()):
        for field in sorted(expected.get(key, {}).keys() | actual.get(key, {}).keys()):
            old = expected.get(key, {}).get(field)
            new = actual.get(key, {}).get(field)
            if old != new:
                errors.append(dict(source=name, key=key, field=field, expected=old, actual=new))


def check_split(directory, split, out, errors):
    path = directory / split / "rankings.jsonl.gz"
    with gzip.open(path, "rt", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError(f"Empty or duplicate question records: {path}")
    metrics = [measure(row, SETTINGS["hybrid"]["descending_scores"]) for row in rows]
    write_csv(out / f"per_question_{split}.csv", metrics)
    compared = {
        (r["id"],): {k: str(v) for k, v in r.items() if not k.startswith("centroid_") and k != "hybrid_check_order"}
        for r in metrics
    }
    name = f"reference_{split}.csv"
    compare(name, csv_records(REFERENCE / name, ["id"]), compared, errors)

    pages = {}
    for row in rows:
        items = dict(zip(row["keys"], row["tokens"]))
        if pages.setdefault(row["page"], items) != items:
            raise ValueError(f"Conflicting page costs at {row['id']}")
    if split == "dev":
        name = "item_tokens_dev.csv"
        tokens = {(p, k): dict(page=p, item=k, content_tokens=str(v))
                  for p, items in pages.items() for k, v in items.items()}
        compare(name, csv_records(REFERENCE / name, ["page", "item"]), tokens, errors)
        for err in errors:
            if err["source"] == name:
                err["question_ids"] = [r["id"] for r in rows if r["page"] == err["key"][0]]
        name = "review_audit/per_question.csv"
        previous = csv_records(HERE / name, ["id"])
        fields = [method + "_last_gold_rank" for method in ("centroid", "tfidf", "minilm", "reference")]
        compare(name, {k: {f: v[f] for f in fields} for k, v in previous.items()},
                {(r["id"],): {f: str(r[f]) for f in fields} for r in metrics}, errors)

    lengths = [v for items in pages.values() for v in items.values()]
    info = {
        "rankings_sha256": sha256(path.read_bytes()).hexdigest(),
        "questions": len(rows), "pages": len(pages), "filings": len({r["filing"] for r in rows}),
        "page_items": len(lengths), "content_tokens": sum(lengths),
        "longest_item": max(lengths), "items_over_254_content_tokens": sum(v > 254 for v in lengths),
        "budget_summary": budget_summary(rows, metrics),
    }
    return rows, metrics, info


def check_sample(rows, metrics, out, errors):
    settings = SETTINGS["audit"]
    budget = settings["item_budget_pct"]
    frame = audit_frame(rows, budget=budget)
    sample = audit_sample(frame, quotas=settings["quotas"], stratum_order=settings["stratum_order"],
                          hash_seed=settings["hash_seed"])
    lexical = np.array([r["tfidf_min_item_budget"] for r in metrics])
    semantic = np.array([r["minilm_min_item_budget"] for r in metrics])
    ref_frame = reference.audit_frame(rows, lexical, semantic, budget=budget)
    ref_sample = reference.audit_sample(ref_frame, seed=settings["hash_seed"])
    compare("audit_frame", {r["id"]: r for r in ref_frame}, {r["id"]: r for r in frame}, errors)
    if sample != ref_sample:
        errors.append(dict(source="audit_sample", expected=ref_sample, actual=sample))
    name = "audit_dryrun_dev.csv"
    write_csv(out / name, sample)
    expected = csv_records(REFERENCE / name, ["id"])
    actual = csv_records(out / name, ["id"])
    compare(name, expected, actual, errors)
    if list(actual) != list(expected):
        errors.append(dict(source=name, field="ordered_ids", expected=list(expected), actual=list(actual)))
    return dict(stratum_order=settings["stratum_order"], hash_seed=settings["hash_seed"],
                frame_matches_reference=frame == ref_frame, sample_matches_reference=sample == ref_sample,
                frame_counts=Counter(r["stratum"][0] for r in frame),
                questions=len(sample), filings=len({r["filing"] for r in sample}))


def compare_bootstrap(metrics, points, draws):
    settings = SETTINGS["bootstrap"]
    filings = [r[settings["cluster"]] for r in metrics]
    indicators = {}
    for method in ("tfidf", "minilm"):
        indicators[method] = np.array([
            [r[f"{method}_min_{unit}_budget"] <= b for unit, b in points] for r in metrics
        ])
    first, second = indicators["tfidf"], indicators["minilm"]
    results = paired_bootstrap(filings, first, second, draws=draws, seed=settings["seed"])
    comparator = reference.ClusterBootstrap(filings, draws=draws, seed=507)
    for i, ((unit, budget), stats) in enumerate(zip(points, results)):
        _, low, high, se, _ = comparator.mean(first[:, i].astype(int) - second[:, i])
        ref = {"low_pp": 100 * low, "high_pp": 100 * high, "se_pp": 100 * se}
        delta = {k: stats[k] - v for k, v in ref.items()}
        # Monte Carlo agreement diagnostic, using the comparator's SE as the scale.
        tolerance = 0.11 * ref["se_pp"]
        ok = abs(delta["se_pp"]) <= 0.03 and max(abs(delta["low_pp"]), abs(delta["high_pp"])) <= tolerance
        yield dict(unit=unit, budget=budget, draws=draws, seed=settings["seed"], reference_seed=507,
                   tfidf_hits=int(first[:, i].sum()), minilm_hits=int(second[:, i].sum()), **stats,
                   **{"reference_" + k: v for k, v in ref.items()},
                   **{"delta_" + k: v for k, v in delta.items()},
                   endpoint_tolerance_pp=tolerance, within_tolerance=bool(ok))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--runs", type=Path, required=True, help="Directory with dev/ and train/ run outputs")
    cli.add_argument("--dev-only", action="store_true", help="Only read development rankings and references")
    cli.add_argument("--out", type=Path, required=True, help="New directory for the cross-check")
    args = cli.parse_args()
    if args.out.exists():
        cli.error(f"Choose a new output directory: {args.out}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    errors = []
    with TemporaryDirectory(dir=args.out.parent) as temporary:
        out = Path(temporary) / "checks"
        out.mkdir()
        dev, metrics, dev_info = check_split(args.runs, "dev", out, errors)
        thresholds = development_thresholds(dev_info["budget_summary"], metrics)
        compare("development_budgets_pct", SETTINGS["development_budgets_pct"], thresholds, errors)
        dev_info["development_budgets_pct"] = thresholds
        sample = check_sample(dev, metrics, out, errors)
        settings = SETTINGS["bootstrap"]
        for unit in ("item", "token"):
            dev_info[f"primary_{unit}_budget_intervals"] = budget_bootstrap(
                [r[settings["cluster"]] for r in metrics],
                {name: [r[f"{name}_min_{unit}_budget"] for r in metrics] for name in dev_info["budget_summary"]},
                target=SETTINGS["primary_target_pct"], draws=settings["draws"], seed=settings["seed"],
            )
        # Replay the development diagnostics at both simulation sizes.
        points = [(unit, b) for unit, budgets in SETTINGS["shared_budgets_pct"].items() for b in budgets]
        boot = list(compare_bootstrap(metrics, points, 10_000))
        outside = [(r["unit"], r["budget"]) for r in boot if not r["within_tolerance"]]
        boot.extend(compare_bootstrap(metrics, points, settings["draws"]))
        write_csv(out / "bootstrap_dev.csv", boot)
        summary = {"settings": SETTINGS, "dev": dev_info, "audit_dryrun": sample,
                   "reference_mismatches": errors, "bootstrap_outside_tolerance_10000": outside}
        if not args.dev_only:
            summary["train"] = check_split(args.runs, "train", out, errors)[2]
        (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        out.rename(args.out)
    print(f"{len(errors)} deterministic mismatches. Bootstrap points outside tolerance at 10,000 draws: {outside}")
    print(f"See {args.out} for IDs, budgets and intervals.")
    if errors or any(not r["within_tolerance"] for r in boot):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
