"""Draw Figure 3 from the saved Qwen test scores at the 50% item budget."""
import csv
import json
from pathlib import Path

import matplotlib

if __name__ == "__main__":
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

if __package__:
    from .paper_style import (
        INK, METHOD_COLORS, METHOD_FILLS, METHOD_HATCHES, apply_publication_style,
        set_panel_title,
    )
else:
    from paper_style import (
        INK, METHOD_COLORS, METHOD_FILLS, METHOD_HATCHES, apply_publication_style,
        set_panel_title,
    )

OUTPUT = Path(__file__).resolve().parent
DATA = OUTPUT.parent / "draft_qwen_extraction" / "test_50"
BASELINES = ("tfidf", "minilm")
METHODS = (*BASELINES, "qwen")
LABELS = {"tfidf": "TF-IDF", "minilm": "MiniLM", "qwen": "Qwen"}


def read_scores(directory):
    summary = json.loads((directory / "results.json").read_bytes())["all_queries_end_to_end"]
    with (directory / "per_question.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 1147 or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Expected all 1,147 unique test questions")
    sizes = [0, 0, 0]
    hits = {m: [0, 0, 0] for m in METHODS}
    # Counts in each pair are baseline-only first, then Qwen-only.
    discordant = {m: [0, 0] for m in BASELINES}
    for row in rows:
        evidence_n = int(row["evidence_n"])
        if evidence_n < 1:
            raise ValueError("Question has no marked evidence")
        group = min(evidence_n, 3) - 1
        sizes[group] += 1
        complete = {}
        for method in METHODS:
            flag = row[f"{method}_complete"]
            if flag not in {"True", "False"}:
                raise ValueError(f"Invalid completion flag in {row['id']}")
            complete[method] = flag == "True"
            hits[method][group] += complete[method]
        if row["qwen_valid"] == "False" and complete["qwen"]:
            raise ValueError("Invalid reply counted as complete")
        for base in BASELINES:
            if complete[base] != complete["qwen"]:
                discordant[base][int(complete["qwen"])] += 1
    for method in METHODS:
        if sum(hits[method]) != summary["methods"][method]["complete"]:
            raise ValueError(f"{method} totals do not match the saved all-question results")
    for base in BASELINES:
        pair = summary["paired_complete"][base]
        if discordant[base] != [pair["baseline_only_complete"], pair["qwen_only_complete"]]:
            raise ValueError(f"{base} paired counts do not match the saved results")
    return sizes, hits, discordant


@matplotlib.rc_context()
def render(directory=DATA, output_dir=OUTPUT):
    sizes, hits, discordant = read_scores(Path(directory))
    apply_publication_style()
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(7.16, 2.45), gridspec_kw={"width_ratios": [1.32, 1]},
    )
    fig.subplots_adjust(left=.075, right=.98, bottom=.27, top=.84, wspace=.34)
    set_panel_title(a, "A", "Coverage by evidence count")
    set_panel_title(b, "B", "Paired disagreements")

    width = .26
    for j, method in enumerate(METHODS):
        x = [i + (j - 1) * width for i in range(3)]
        rates = [100 * n / total for n, total in zip(hits[method], sizes)]
        bars = a.bar(
            x, rates, width * .93, color=METHOD_FILLS[method],
            edgecolor=METHOD_COLORS[method], hatch=METHOD_HATCHES[method],
            linewidth=.85, label=LABELS[method],
        )
        a.bar_label(bars, labels=[f"{v:.1f}" for v in rates], padding=2, fontsize=7.7)
    a.set(ylabel="Complete evidence coverage (%)", ylim=(0, 112), yticks=[0, 25, 50, 75, 100])
    a.set_xticks(range(3), [f"{label}\n(n = {n})" for label, n in
                             zip(("1 item", "2 items", "3+ items"), sizes)])
    a.grid(axis="y")
    a.legend(loc="lower center", bbox_to_anchor=(.3, .002), bbox_transform=fig.transFigure,
             ncol=3, handlelength=1.35, handletextpad=.4, columnspacing=1.4)

    b.grid(axis="x")
    b.axvline(0, color=INK, lw=.8, zorder=2)
    for y, base in enumerate(BASELINES):
        baseline_only, qwen_only = discordant[base]
        for method, length in ((base, -baseline_only), ("qwen", qwen_only)):
            b.barh(
                y, length, height=.39, color=METHOD_FILLS[method],
                edgecolor=METHOD_COLORS[method], hatch=METHOD_HATCHES[method],
                linewidth=.85,
            )
            # Knock out the hatch behind the digits for clear grayscale printing.
            b.text(length / 2, y, str(abs(length)), color=INK, weight="bold",
                   ha="center", va="center", fontsize=8.4,
                   bbox={"facecolor": METHOD_FILLS[method], "edgecolor": "none", "pad": 1.1})
    b.set(xlim=(-105, 105), ylim=(1.55, -.82), xticks=[-100, -50, 0, 50, 100],
          xlabel="Number of questions")
    b.set_yticks([0, 1], [LABELS[m] for m in BASELINES])
    b.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{abs(v):g}"))
    b.tick_params(axis="y", length=0)
    b.spines["left"].set_visible(False)
    for x, txt in ((.25, "Baseline only"), (.75, "Qwen only")):
        b.text(x, .98, txt, transform=b.transAxes, va="top", ha="center", fontsize=8)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_dir / "qwen_comparison.pdf", metadata={
        "Title": "Evidence coverage and paired outcomes at the 50% item budget",
        "CreationDate": None, "ModDate": None,
    })
    return fig


if __name__ == "__main__":
    plt.close(render())
