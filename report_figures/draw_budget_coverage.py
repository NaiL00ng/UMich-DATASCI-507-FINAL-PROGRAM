"""Draw the paper's item-budget figure from the three frozen test summary CSVs.

Run this file with Python and Matplotlib. The output PDF is saved beside it.
"""

import csv
from pathlib import Path

import matplotlib

if __name__ == "__main__":
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.transforms import ScaledTranslation


if __package__:
    from .paper_style import COMPARISON_DASH, INK, METHOD_COLORS, apply_publication_style, set_panel_title
else:
    from paper_style import COMPARISON_DASH, INK, METHOD_COLORS, apply_publication_style, set_panel_title


OUTPUT = Path(__file__).resolve().parent
DATA = OUTPUT.parent / "verification" / "final_results" / "test"
BUDGETS = (25, 50, 75)
GRID = list(range(101))

# Label, color, line style, marker, and display offset (points) for CI marks.
# The two focal methods are nudged apart at their shared nominal budgets.
STYLES = {
    "tfidf": ("Query TF-IDF", METHOD_COLORS["tfidf"], "-", "o", -3.0),
    "minilm": ("Frozen MiniLM", METHOD_COLORS["minilm"], COMPARISON_DASH, "s", 3.0),
    "hybrid": ("Hybrid", METHOD_COLORS["hybrid"], (0, (1, 1.6)), "^", 0.0),
    "reference": ("FinQA archive", METHOD_COLORS["reference"], (0, (5, 2, 1, 2)), "D", 0.0),
    "centroid": ("Page centroid", METHOD_COLORS["centroid"], (0, (6, 3)), "v", 0.0),
    "uniform": ("Uniform (expected)", METHOD_COLORS["uniform"], (0, (1, 2)), None, 0.0),
}


def read_csv(name, summary_dir=DATA):
    with (summary_dir / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def interval(row):
    return tuple(float(row[key]) for key in ("low_filing", "value", "high_filing"))


def read_results(summary_dir=DATA):
    curves = {method: {} for method in STYLES}
    for row in read_csv("curves.csv", summary_dir):
        if row["unit"] == "item":
            curves[row["method"]][int(row["budget"])] = float(row["coverage"])
    for row in read_csv("expected_item_curves.csv", summary_dir):
        curves["uniform"][int(row["item_budget_pct"])] = float(row["uniform_coverage_pct"])

    intervals = {}
    differences = {}
    for row in read_csv("shared_budgets.csv", summary_dir):
        if row["unit"] != "item":
            continue
        budget = int(row["budget"])
        if row["kind"] == "coverage":
            intervals[row["first"], budget] = interval(row)
        elif (row["first"], row["second"]) == ("tfidf", "minilm"):
            differences[budget] = interval(row)

    for method, curve in curves.items():
        if sorted(curve) != GRID or curve[0] != 0 or curve[100] != 100:
            raise ValueError(f"Incomplete item-budget grid for {method}")
        if method != "uniform":
            for budget in BUDGETS:
                lo, value, hi = intervals[method, budget]
                if abs(curve[budget] - value) > 1e-8 or not lo <= value <= hi:
                    raise ValueError(f"Inconsistent interval for {method} at {budget}%")
    if sorted(differences) != list(BUDGETS):
        raise ValueError("Missing paired item-budget contrast")
    return curves, intervals, differences


def plot_coverage(ax, curves, intervals):
    ax.grid(axis="y")
    ax.axhline(90, color="#90959A", linestyle=(0, (2, 3)), linewidth=0.7)
    handles = {}
    for method in reversed(STYLES):
        label, color, linestyle, marker, offset = STYLES[method]
        width = 1.65 if method in ("tfidf", "minilm") else 1.1
        ax.step(GRID, [curves[method][b] for b in GRID], where="post",
                color=color, linewidth=width, linestyle=linestyle)
        handles[method] = Line2D([], [], color=color, linewidth=width, linestyle=linestyle,
                                 marker=marker, markersize=3.5, markerfacecolor="white",
                                 markeredgewidth=0.85, label=label)
        if method == "uniform":
            continue
        transform = ax.transData + ScaledTranslation(offset / 72, 0, ax.figure.dpi_scale_trans)
        for budget in BUDGETS:
            lo, center, hi = intervals[method, budget]
            ax.errorbar(budget, center, yerr=[[center - lo], [hi - center]], fmt=marker,
                        color=color, markersize=2.7, markerfacecolor="white",
                        markeredgewidth=0.75, elinewidth=0.75, capsize=1.6,
                        capthick=0.75, transform=transform, zorder=4)

    ax.set(xlim=(0, 100), ylim=(0, 102), xticks=(0, *BUDGETS, 100),
           yticks=(0, 25, 50, 75, 90, 100), xlabel="Item budget (% of page items)",
           ylabel="Complete evidence coverage (%)")
    return [handles[key] for key in STYLES]


def plot_differences(ax, differences):
    ax.grid(axis="x")
    ax.axvline(0, color=INK, linewidth=0.9)
    for row, budget in enumerate(BUDGETS):
        lo, center, hi = differences[budget]
        ax.errorbar(center, row, xerr=[[center - lo], [hi - center]], fmt="o",
                    color=INK, markersize=4.5, elinewidth=1.15,
                    capsize=3.3, capthick=1.0, zorder=3)
        signed = f"{center:+.2f}".replace("-", "−")
        ax.annotate(signed, (center, row), xytext=(0, 7), textcoords="offset points",
                    fontsize=8.5, ha="center", color=INK,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.25})
    ax.set(xlim=(-6, 6), ylim=(2.5, -0.6), xticks=(-6, -4, -2, 0, 2, 4, 6),
           yticks=range(len(BUDGETS)), yticklabels=[f"{b}%" for b in BUDGETS],
           xlabel="Coverage difference (percentage points)", ylabel="Item budget")


@matplotlib.rc_context()
def render(summary_dir=DATA, output_dir=OUTPUT):
    """Save Figure 1 from the supplied summary CSVs and return the open figure."""
    curves, intervals, differences = read_results(Path(summary_dir))
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    apply_publication_style()
    fig, (coverage, difference) = plt.subplots(
        1, 2, figsize=(7.16, 2.69), gridspec_kw={"width_ratios": [1.44, 1]})
    fig.subplots_adjust(left=0.070, right=0.984, bottom=0.27, top=0.865, wspace=0.34)
    for ax in (coverage, difference):
        ax.tick_params(pad=2.8)
    set_panel_title(coverage, "A", "Coverage across item budgets")
    set_panel_title(difference, "B", "TF-IDF minus MiniLM")
    handles = plot_coverage(coverage, curves, intervals)
    plot_differences(difference, differences)
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.51, 0.005),
               ncol=len(handles), fontsize=7.8, frameon=False, handlelength=1.9,
               handletextpad=0.45, columnspacing=1.05)
    fig.savefig(output_dir / "budget_coverage.pdf", metadata={
        "Title": "The automatic score and paired differences on the FinQA test set",
        "CreationDate": None, "ModDate": None,
    })
    return fig


def main():
    plt.close(render())


if __name__ == "__main__":
    main()
