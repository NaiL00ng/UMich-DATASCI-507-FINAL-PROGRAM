"""Summarize two archived FinQA ranking runs using the pre-test analysis settings.

python -m verification.final_summary --dev DEV/rankings.jsonl.gz \
  --eval EVAL/rankings.jsonl.gz --settings verification/freeze_settings.json --out NEW_DIR
"""
import argparse
import csv
import gzip
import hashlib
import json
from math import hypot
from pathlib import Path
from statistics import NormalDist
from tempfile import TemporaryDirectory

import numpy as np

from verification.paired_bootstrap import budget_bootstrap, coverage_bootstrap, paired_bootstrap
from verification.ranking_metrics import measure


UNITS = ("item", "token")
PAIRS = (("tfidf", "minilm"), ("hybrid", "tfidf"), ("hybrid", "minilm"))


def load_archive(path, config, config_digest, *, development=False):
    """Validate the run record and derive costs from the archived permutations."""
    run_bytes = path.with_name("run.json").read_bytes()
    run = json.loads(run_bytes)
    if development and run["split"] != "dev":
        raise ValueError(f"Expected a development run: {path}")
    if run["split"] == "test" and config["status"] != "frozen":
        raise ValueError("Test summaries require a frozen configuration.")
    if run.get("settings_sha256", config_digest) != config_digest:
        raise ValueError(f"Run and analysis settings differ: {path}")
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if run.get("rankings_sha256", digest) != digest:
        raise ValueError(f"Archive digest disagrees with run record: {path}")

    rows = []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            metric = measure(row, config["hybrid"]["descending_scores"])
            row["company"] = row["filing"].split("/", 1)[0]
            row["minimum"] = {method: {unit: metric[f"{method}_min_{unit}_budget"] for unit in UNITS}
                              for method in row["order"]}
            rows.append(row)
    ids = {row["id"] for row in rows}
    excluded = run["excluded"]
    all_questions = len(rows) + len(excluded)
    if (not rows or run["questions"] != len(rows) or len(ids) != len(rows)
            or ids.intersection(excluded) or run.get("total_questions", all_questions) != all_questions):
        raise ValueError(f"Invalid question counts or excluded IDs: {path}")
    methods = set(rows[0]["order"])
    if any(set(row["order"]) != methods for row in rows):
        raise ValueError(f"Inconsistent available methods: {path}")
    reference = run.get("reference")
    if reference is not None and reference["available"] != ("reference" in methods):
        raise ValueError(f"Run and archive disagree about the released retriever: {path}")
    info = dict(sha256=digest, run_sha256=hashlib.sha256(run_bytes).hexdigest(), split=run["split"],
                questions=len(rows), all_questions=all_questions, excluded=excluded, reference=reference,
                companies=len({r["company"] for r in rows}), filings=len({r["filing"] for r in rows}),
                pages=len({r["page"] for r in rows}), methods=sorted(methods))
    return rows, info


def write_table(path, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def minimum_arrays(rows, methods):
    return {(name, unit): np.array([r["minimum"][name][unit] for r in rows])
            for name in methods for unit in UNITS}


def compute_results(development, evaluation, dev_info, eval_info, cfg):
    thresholds = cfg["development_budgets_pct"]
    targets = cfg["coverage_targets_pct"]
    primary = cfg["primary_target_pct"]
    budgets = cfg["shared_budgets_pct"]
    sampling = cfg["bootstrap"]
    levels = [sampling["cluster"], sampling["sensitivity_cluster"]]
    rep = dict(seed=sampling["seed"], draws=sampling["draws"])
    methods = eval_info["methods"]
    dev_min = minimum_arrays(development, dev_info["methods"])
    eval_min = minimum_arrays(evaluation, methods)
    for (method, unit), x in dev_min.items():
        sorted_min = np.sort(x)
        for target in targets:
            required = (target * len(x) + 99) // 100
            if sorted_min[required - 1] != thresholds[method][unit][str(target)]:
                raise ValueError(f"Development threshold mismatch for {method}/{unit}/{target}")

    results = {"targets": {}, "budget_intervals": {}, "transfer": {}, "shared": {}}
    curve_rows = []
    # Include every eligible question in primary estimates. Count excluded questions
    # as failures in additional point estimates to show denominator sensitivity.
    total = len(evaluation)
    all_total = eval_info["all_questions"]
    fixed_keys, dev_keys = {}, {}
    for (method, unit), x in eval_min.items():
        cumulative = np.bincount(x, minlength=101).cumsum()
        for b, hits in enumerate(cumulative):
            curve_rows.append(dict(method=method, unit=unit, budget=b, complete=int(hits), questions=total,
                                   coverage=100 * hits / total, all_questions=all_total,
                                   coverage_all_questions=100 * hits / all_total))
        for target in targets:
            key = f"{method}|{unit}|{target}"
            need = (target * total + 99) // 100
            b = int(cumulative.searchsorted(need))
            need_all = (target * all_total + 99) // 100
            results["targets"][key] = dict(budget=b, need=need, complete=int(cumulative[b]),
                                            complete_one_step_earlier=int(cumulative[b-1]) if b else 0,
                                            all_questions=all_total, need_all_questions=need_all,
                                            budget_all_questions=int(cumulative.searchsorted(need_all))
                                            if need_all <= total else None)
            dev_budget = thresholds[method][unit][str(target)]
            fixed_keys[("transfer", key)] = x <= dev_budget
            dev_keys[("transfer", key)] = dev_min[method, unit] <= dev_budget
        for b in budgets[unit]:
            key = f"single|{method}|{unit}|{b}"
            fixed_keys[("shared", key)] = x <= b

    paired_keys = {}
    for first, second in PAIRS:
        for unit in UNITS:
            for b in budgets[unit]:
                key = f"paired|{first}|{second}|{unit}|{b}"
                paired_keys[key] = (eval_min[first, unit] <= b, eval_min[second, unit] <= b)

    def rate_columns(values, clusters):
        stats = coverage_bootstrap(clusters, np.column_stack(list(values.values())), **rep)
        return dict(zip(values, stats, strict=True))

    dev_stats, eval_stats, paired_stats = {}, {}, {}
    for level in levels:
        dev_clusters = [r[level] for r in development]
        eval_clusters = [r[level] for r in evaluation]
        dev_stats[level] = rate_columns(dev_keys, dev_clusters)
        eval_stats[level] = rate_columns(fixed_keys, eval_clusters)
        left, right = zip(*paired_keys.values())
        stats = paired_bootstrap(eval_clusters, np.column_stack(left), np.column_stack(right), **rep)
        paired_stats[level] = dict(zip(paired_keys, stats, strict=True))
        for unit in UNITS:
            minima = {name: eval_min[name, unit] for name in methods}
            for name, st in budget_bootstrap(eval_clusters, minima, target=primary, **rep).items():
                results["budget_intervals"][f"{name}|{unit}|{level}"] = st

    z = NormalDist().inv_cdf(0.975)
    for tag, hit in fixed_keys.items():
        section, key = tag
        if section == "transfer":
            method, unit, target = key.split("|")
            dev_hit = dev_keys[tag]
            delta = 100 * (hit.mean() - dev_hit.mean())
            row = dict(method=method, unit=unit, target=int(target),
                       development_budget=thresholds[method][unit][target], coverage=100 * hit.mean(),
                       minus_target=100 * hit.mean() - int(target), difference=delta,
                       development_complete=int(dev_hit.sum()), development_questions=len(development),
                       development_coverage=100 * dev_hit.mean())
            for level in levels:
                se = hypot(dev_stats[level][tag]["se"], eval_stats[level][tag]["se"])
                row.update({f"difference_se_{level}": se, f"difference_low_{level}": delta - z * se,
                            f"difference_high_{level}": delta + z * se})
        else:
            _, method, unit, b = key.split("|")
            row = dict(kind="coverage", first=method, second="", unit=unit, budget=int(b),
                       value=100 * hit.mean())
        row.update(complete=int(hit.sum()), questions=total, all_questions=all_total,
                   coverage_all_questions=100 * hit.sum() / all_total)
        for level in levels:
            row.update({f"{name}_{level}": eval_stats[level][tag][name] for name in ("low", "high", "se")})
        results[section][key] = row

    for key, (left, right) in paired_keys.items():
        _, first, second, unit, b = key.split("|")
        row = dict(kind="difference", first=first, second=second, unit=unit, budget=int(b),
                   complete=int((left & ~right).sum()), only_second=int((~left & right).sum()), questions=total,
                   value=paired_stats[levels[0]][key]["difference_pp"], all_questions=all_total)
        row["difference_all_questions"] = 100 * (row["complete"] - row["only_second"]) / all_total
        for level in levels:
            row.update({f"{name}_{level}": paired_stats[level][key][f"{name}_pp"] for name in ("low","high","se")})
        results["shared"][key] = row

    for row in curve_rows:
        key = f"single|{row['method']}|{row['unit']}|{row['budget']}"
        if key in results["shared"]:
            cell = results["shared"][key]
            for level in levels:
                for field in ("low", "high", "se"):
                    row[f"{field}_{level}"] = cell[f"{field}_{level}"]
    return results, curve_rows


def main():
    from verification.final_diagnostics import diagnostics

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dev", type=Path, required=True)
    cli.add_argument("--eval", type=Path, required=True)
    cli.add_argument("--settings", type=Path, default=Path(__file__).with_name("freeze_settings.json"))
    cli.add_argument("--out", type=Path, required=True, help="New output directory")
    args = cli.parse_args()
    if args.out.exists():
        cli.error(f"Choose a new output directory: {args.out}")
    settings = args.settings.read_bytes()
    config = json.loads(settings)
    digest = hashlib.sha256(settings).hexdigest()
    dev, dev_info = load_archive(args.dev, config, digest, development=True)
    ev, eval_info = load_archive(args.eval, config, digest)
    results, curves = compute_results(dev, ev, dev_info, eval_info, config)
    label = {"train": "training", "dev": "development"}.get(eval_info["split"], eval_info["split"])
    results.update(label=label, settings_sha256=digest,
                   archives=dict(dev=dev_info, evaluation=eval_info))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.out.parent) as temp:
        out = Path(temp) / "summary"
        out.mkdir()
        results.update(diagnostics(dev, ev, config, out))
        write_table(out / "curves.csv", curves)
        write_table(out / "transfer.csv", list(results["transfer"].values()))
        write_table(out / "shared_budgets.csv", list(results["shared"].values()))
        (out / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        out.rename(args.out)
    print(f"{eval_info['split']}: {len(ev)}/{eval_info['all_questions']} questions, "
          f"{len(curves)} curve points. Results at {args.out}")


if __name__ == "__main__":
    main()
