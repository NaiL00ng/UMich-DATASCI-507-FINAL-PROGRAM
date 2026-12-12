"""Render the results summary from the complete, scored test run."""
import argparse
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = 1147
METHODS = {"qwen": "Qwen3.5-9B", "tfidf": "TF-IDF", "minilm": "MiniLM"}
LEVELS = {"annual_report": "Annual report", "company": "Company"}


def interval(gap, lo, hi):
    return f"[{gap[lo]:+.1f}, {gap[hi]:+.1f}]"


def render(result, rows):
    full = result["all_queries_end_to_end"]
    same_valid = result["valid_replies_only"]
    if (result["questions"] != N or len(rows) != N or len({r["id"] for r in rows}) != N
            or result["valid"] != sum(r["qwen_valid"] == "True" for r in rows)):
        raise ValueError("Expected complete, aligned results on 1,147 unique test questions")
    cluster = full["cluster_intervals"]
    sections = [
        "# Qwen test results at a 50% item budget", "",
        f"For each of the {N:,} FinQA test questions, each method could select half the items on the source page, "
        "rounded down. Missing any item that the FinQA annotators marked as evidence counted as incomplete coverage. "
        f"The main analysis includes all {N:,} questions and counts invalid Qwen replies as failures. "
        "[Paired results by question](per_question.csv)", "",
        "| Method | Questions with complete coverage | Complete coverage | Marked items retained / total |",
        "|---|---:|---:|---:|",
    ]
    for method, label in METHODS.items():
        m = full["methods"][method]
        counted = sum(row[f"{method}_complete"] == "True" for row in rows)
        if counted != m["complete"] or m["cases"] != N:
            raise ValueError(f"CSV and summary disagree for {method}")
        sections.append(f"| {label} | {counted:,} / {N:,} | {m['complete_rate']:.1%} | "
                        f"{m['found_evidence']:,} / {m['total_evidence']:,} |")
    sections.extend(["", "## Paired differences and uncertainty", "",
        "Each difference is Qwen's complete coverage minus the baseline's, in percentage points. "
        f"The primary analysis resampled {cluster['annual_report']['clusters']} annual reports. "
        f"The sensitivity analysis resampled {cluster['company']['clusters']} companies. "
        f"Both analyses used {result['bootstrap']['draws']:,} bootstrap draws with seed {result['bootstrap']['seed']} "
        "and applied the same cluster weights to all three methods in each draw. The table gives 95% percentile intervals "
        "for each comparison and 97.5% intervals with a Bonferroni adjustment for the two comparisons within each grouping.", "",
        "| Baseline | Only Qwen complete | Only baseline complete | Both complete | Neither complete | Difference (pp) |",
        "|---|---:|---:|---:|---:|---:|"])
    for base, pair in full["paired_complete"].items():
        sections.append(f"| {METHODS[base]} | {pair['qwen_only_complete']} | {pair['baseline_only_complete']} | "
                        f"{pair['both_complete']} | {pair['neither_complete']} | "
                        f"{pair['difference_percentage_points']:+.1f} |")
    sections.extend(["", "| Baseline | Annual report 95% | Annual report 97.5% | Company 95% | Company 97.5% |",
                     "|---|---:|---:|---:|---:|"])
    interpretations = []
    for base in full["paired_complete"]:
        cells = [METHODS[base]]
        directions = []
        for level in LEVELS:
            gap = cluster[level]["paired_differences"][base]
            cells.extend([interval(gap, "lower95_pp", "upper95_pp"),
                          interval(gap, "lower97_5_pp", "upper97_5_pp")])
            directions.append(int(gap["lower97_5_pp"] > 0) - int(gap["upper97_5_pp"] < 0))
        sections.append("| " + " | ".join(cells) + " |")
        if directions == [1, 1] or directions == [-1, -1]:
            relation = "higher" if directions[0] == 1 else "lower"
            interpretations.append(f"At this budget, both adjusted intervals indicate {relation} coverage for Qwen than for {METHODS[base]}.")
        elif directions == [0, 0]:
            interpretations.append(f"For Qwen versus {METHODS[base]}, both adjusted intervals include zero, so the direction of the difference remains uncertain.")
        else:
            interpretations.append(f"For Qwen versus {METHODS[base]}, whether the adjusted interval includes zero depends on the clustering level.")
    sections.extend(["", " ".join(interpretations), "", "## Item ID validity and timing", "",
        f"Qwen's first reply met the prespecified criteria for {result['valid']:,} of {N:,} questions. "
        f"The remaining {result['invalid']:,} replies were invalid."])
    if result["invalid"]:
        issues = ", ".join(f"`{key}` ({n})" for key, n in sorted(result["validity_issue_counts"].items()))
        sections.append(f"A reply could trigger more than one flag. Counts by flag were {issues}.")
        if result["valid"]:
            rates = [f"{same_valid['methods'][method]['complete_rate']:.1%} for {label}"
                     for method, label in METHODS.items()]
            sections.append(f"On the same {result['valid']:,} questions with valid Qwen replies, complete coverage "
                            f"was {', '.join(rates[:-1])}, and {rates[-1]}.")
    t = result["latency"]
    if t["timed_requests"]:
        sections.extend(["", f"The {t['timed_requests']:,} timed Qwen requests took "
                         f"{t['total_seconds']/60:.1f} minutes in total, averaging {t['mean_seconds']:.2f} seconds per question. "
                         f"The median was {t['median_seconds']:.2f} seconds and the 95th percentile was "
                         f"{t['p95_nearest_rank_seconds']:.2f} seconds. Both baselines used archived rankings."])
    sections.extend(["", "## Scope and reproducibility", "",
        "The baseline test results and Qwen development pilot were already available when the design for this "
        "additional evaluation was set. The protocol fixed Qwen's prompt, input order, budget, error handling, and "
        "statistical methods before the first test request. This evaluation measures retention of marked evidence "
        "on a known page at a 50% item budget. "
        "Coverage curves across other budgets, the budget needed to reach 90% coverage, and downstream answer accuracy "
        "each require separate evaluation.", "",
        "[Frozen protocol](freeze.json) · [Protocol SHA-256](freeze.sha256) · [Raw replies](outputs.jsonl) · "
        "[Selected excerpts](qwen_excerpts.jsonl) · [Full results with input and output checksums](results.json)", ""])
    return "\n".join(sections)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--folder", type=Path, default=HERE)
    folder = cli.parse_args().folder
    result = json.loads((folder / "results.json").read_bytes())
    with (folder / "per_question.csv").open(encoding="utf-8", newline="") as stream:
        report = render(result, list(csv.DictReader(stream)))
    (folder / "RESULTS.md").write_text(report, encoding="utf-8")
