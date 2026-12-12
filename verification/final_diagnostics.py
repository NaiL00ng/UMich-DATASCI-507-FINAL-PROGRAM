"""Descriptive FinQA diagnostics from ranked archives, using strict gold IDs."""
import csv
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from itertools import accumulate
from math import comb, fsum

from verification.audit_sampler import audit_frame, audit_sample


def _expected_curve(patterns):
    """Sum hypergeometric expectations exactly across pages sharing a pattern.

    A pattern is (page size, higher-ranked count, tie-block size, gold in block).
    The uniform baseline is the special case where the block is the whole page.
    """
    expected = [Fraction(0) for _ in range(101)]
    for (size, higher, block, gold), count in patterns.items():
        denominator = comb(block, gold)
        for budget in range(101):
            slots = min(block, max(0, size * budget // 100 - higher))
            expected[budget] += Fraction(count * comb(slots, gold), denominator)
    return expected


def _first_budgets(curve, n, targets):
    return {str(target): next(i for i, hits in enumerate(curve) if 100 * hits >= target * n)
            for target in targets}


def _uniform(rows):
    return _expected_curve(Counter((q["n"], 0, q["n"], q["m"]) for q in rows))


def _tie_curves(rows, targets):
    """Perturb equal scores only. The last gold score identifies the relevant block."""
    limits = {(u, label): [] for u in ("item", "token") for label in (
        "text-first rule (frozen)", "gold first inside ties", "gold last inside ties")}
    patterns = Counter()
    for q in rows:
        gold, scores, costs = set(q["gold"]), q["scores"]["tfidf"], q["tokens"]
        weakest = min(scores[i] for i in gold)
        higher = [i for i, score in enumerate(scores) if score > weakest]
        tied = [i for i, score in enumerate(scores) if score == weakest]
        tied_gold = gold.intersection(tied)
        patterns[q["n"], len(higher), len(tied), len(tied_gold)] += 1
        total = int(sum(costs))
        cost_above = sum(int(costs[i]) for i in higher)
        for label, subset in (("gold first inside ties", tied_gold), ("gold last inside ties", tied)):
            item_limit = len(higher) + len(subset)
            token_limit = cost_above + sum(int(costs[i]) for i in subset)
            limits["item", label].append((100 * item_limit + q["n"] - 1) // q["n"])
            limits["token", label].append((100 * token_limit + total - 1) // total)
        for unit in ("item", "token"):
            limits[unit, "text-first rule (frozen)"].append(q["minimum"]["tfidf"][unit])
    result = {}
    for (unit, label), minima in limits.items():
        ordered = sorted(minima)
        result[f"{unit}|{label}"] = [ordered[(len(rows) * t + 99) // 100 - 1] for t in targets]
    expected = _expected_curve(patterns)
    result["item|random order, exact expectation"] = list(_first_budgets(expected, len(rows), targets).values())
    return result, expected


def _groups(dev, rows, methods, dev_budgets, primary, shared):
    labels = {1: "1", 2: "2", 3: "3+"}
    counts = Counter(min(q["m"], 3) for q in dev)
    result = {}
    for method in methods:
        for budget in sorted({shared, dev_budgets[method]["item"][primary]}):
            cells = {label: [0, 0] for label in labels.values()}
            filings = {label: set() for label in labels.values()}
            for q in rows:
                label = labels[min(q["m"], 3)]
                cells[label][0] += int(q["minimum"][method]["item"] <= budget)
                cells[label][1] += 1
                filings[label].add(q["filing"])
            # A positive-weight subgroup needs at least one evaluation observation.
            mix = None
            if all(cells[labels[g]][1] for g in counts):
                mix = fsum(100 * n_dev / len(dev) * cells[labels[g]][0] / cells[labels[g]][1]
                           for g, n_dev in counts.items())
            result[f"{method}|{budget}"] = {
                "cells": cells,
                "filings": {label: len(ids) for label, ids in filings.items()},
                "coverage": sum(cell[0] for cell in cells.values()) * 100 / len(rows),
                "with_development_mix": mix,
            }
    return result


def _realized_tokens(rows, methods, dev_budgets, primary):
    result = {}
    for method in methods:
        item_b, token_b = (dev_budgets[method][u][primary] for u in ("item", "token"))
        item_shares, token_shares = [], []
        for q in rows:
            prefix = list(accumulate((int(q["tokens"][i]) for i in q["order"][method]), initial=0))
            total = prefix[-1]
            item_k = q["n"] * item_b // 100
            token_k = bisect_right(prefix, total * token_b // 100) - 1
            item_shares.append(prefix[item_k] / total)
            token_shares.append(prefix[token_k] / total)
        for unit, b, shares in (("item", item_b, item_shares), ("token", token_b, token_shares)):
            result[f"{method}|{unit}"] = {"budget": b, "mean_share": 100 * fsum(shares) / len(rows)}
    return result


def _misses(rows, shared, methods):
    result = {}
    for method in methods:
        counts = dict.fromkeys(("questions_incomplete", "of_which_single_evidence", "gold_items_left_out",
                                "table_rows", "text_spans", "tfidf_score_zero", "exactly_one_left_out",
                                "tfidf_score_tied_with_another_item"), 0)
        for q in rows:
            k = q["n"] * shared // 100
            missed = set(q["gold"]).difference(q["order"][method][:k])
            if not missed:
                continue
            scores = q["scores"]["tfidf"]
            frequencies = Counter(scores)
            counts["questions_incomplete"] += 1
            counts["of_which_single_evidence"] += int(q["m"] == 1)
            counts["exactly_one_left_out"] += int(len(missed) == 1)
            counts["gold_items_left_out"] += len(missed)
            counts["table_rows"] += sum(q["keys"][i].startswith("table_") for i in missed)
            counts["text_spans"] += sum(q["keys"][i].startswith("text_") for i in missed)
            counts["tfidf_score_zero"] += sum(int(scores[i] == 0) for i in missed)
            counts["tfidf_score_tied_with_another_item"] += sum(frequencies[scores[i]] > 1 for i in missed)
        result[method] = counts
    return result


def diagnostics(dev_rows, eval_rows, settings, out):
    """Return reference-comparable statistics and write the case list and two expected curves."""
    targets = settings["coverage_targets_pct"]
    primary = str(settings["primary_target_pct"])
    budgets = settings["development_budgets_pct"]
    audit = settings["audit"]
    shared = audit["item_budget_pct"]
    methods = tuple(eval_rows[0]["order"])
    dev_curve = _uniform(dev_rows)
    dev_points = budgets["uniform_expected"]["item"]
    if _first_budgets(dev_curve, len(dev_rows), targets) != dev_points:
        raise ValueError("Frozen uniform thresholds differ from the development archive.")
    eval_curve = _uniform(eval_rows)
    n = len(eval_rows)
    ties, tie_curve = _tie_curves(eval_rows, targets)
    with (out / "expected_item_curves.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("item_budget_pct", "questions", "uniform_coverage_pct", "tfidf_random_tie_coverage_pct"))
        for b in range(101):
            writer.writerow((b, n, float(100 * eval_curve[b] / n), float(100 * tie_curve[b] / n)))
    uniform_transfer = {}
    for target, b in dev_points.items():
        coverage = 100 * eval_curve[b] / n
        dev_coverage = 100 * dev_curve[b] / len(dev_rows)
        uniform_transfer[target] = {"budget": b, "expected_complete": float(eval_curve[b]),
                                    "questions": n, "expected_coverage": float(coverage),
                                    "development_expected_coverage": float(dev_coverage),
                                    "difference": float(coverage - dev_coverage)}

    frame = audit_frame(eval_rows, budget=shared)
    sample = audit_sample(frame, quotas=audit["quotas"], stratum_order=audit["stratum_order"],
                          hash_seed=audit["hash_seed"])
    with (out / "audit_sample.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=("stratum", "id", "filing", "evidence_items", "page_items",
                                               "gold_kept_tfidf", "gold_kept_minilm"))
        writer.writeheader()
        writer.writerows(sample)
    def stratum_counts(records):
        counts = Counter(r["stratum"][0] for r in records)
        return {s: counts[s] for s in audit["stratum_order"]}
    return {
        "uniform": _first_budgets(eval_curve, n, targets),
        "uniform_transfer": uniform_transfer,
        "ties": ties,
        "evidence_groups": _groups(dev_rows, eval_rows, methods, budgets, primary, shared),
        "kept_tokens": _realized_tokens(eval_rows, methods, budgets, primary),
        "misses": _misses(eval_rows, shared, [m for m in ("tfidf", "minilm", "hybrid") if m in methods]),
        "audit": {"frame": stratum_counts(frame), "sample": stratum_counts(sample),
                  "filings": len({r["filing"] for r in sample}), "ids": [r["id"] for r in sample]},
    }
