"""Draw Fig. 2: complete-evidence coverage by number of marked evidence items (test set).

Reads the saved test rankings only (verification/final_runs/test/rankings.jsonl.gz) and uses the saved orderings.
All three figures share the figures4papers-based style in paper_style.py.
Descriptive figure: no resampling, no intervals. The curves are also written to evidence_groups_plotted.csv.
Usage, from the project root (needs Matplotlib):  python report_figures/draw_evidence_groups.py
"""
import csv
import gzip
import json
from pathlib import Path

import matplotlib

if __name__ == "__main__":
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

if __package__:
    from .paper_style import COMPARISON_DASH, INK, METHOD_COLORS, apply_publication_style
else:
    from paper_style import COMPARISON_DASH, INK, METHOD_COLORS, apply_publication_style


OUTPUT = Path(__file__).resolve().parent
ARCHIVE = OUTPUT.parent / "verification" / "final_runs" / "test" / "rankings.jsonl.gz"
GRID = list(range(101))
# Same colours, line styles and labels as Fig. 1.
STYLES = {"tfidf": ("Query TF-IDF", METHOD_COLORS["tfidf"], "-"), "minilm": ("Frozen MiniLM", METHOD_COLORS["minilm"], COMPARISON_DASH)}
GROUPS = {1: "1 item", 2: "2 items", 3: "3+ items"}


def minimum_budgets(archive=ARCHIVE):
    """Smallest whole-percent item budget that keeps every marked item, per question and method."""
    rows = []
    with gzip.open(archive, "rt", encoding="utf-8") as stream:
        for line in stream:
            q = json.loads(line)
            n, gold = len(q["keys"]), set(q["gold"])
            needed = {}
            for method in STYLES:
                last = max(rank for rank, item in enumerate(q["order"][method], 1) if item in gold)
                needed[method] = -(-100 * last // n)
            rows.append((min(len(gold), 3), needed))
    return rows


def curves(rows):
    result, sizes = {}, {}
    for group in GROUPS:
        members = [needed for g, needed in rows if g == group]
        sizes[group] = len(members)
        for method in STYLES:
            result[method, group] = [100 * sum(m[method] <= b for m in members) / len(members) for b in GRID]
    return result, sizes


def place_labels(fig, ax, data):
    """Direct labels for the three groups, in ink. Each label sits just below its own pair of curves, at the
    position nearest a preferred budget where its box stays clear of every other curve by a fixed margin."""
    fig.canvas.draw()
    to_data = ax.transData.inverted()
    preferred = {1: 24, 2: 36, 3: 62}
    for group in GROUPS:
        text = ax.text(0, 0, GROUPS[group], fontsize=8, color=INK, ha="left", va="top")
        box = text.get_window_extent(fig.canvas.get_renderer())
        (x0, y0), (x1, y1) = to_data.transform((box.x0, box.y0)), to_data.transform((box.x1, box.y1))
        width, height, margin = x1 - x0, y1 - y0, 2.5
        own = [min(data[m, group][b] for m in STYLES) for b in GRID]
        candidates = []
        for x in range(6, int(99 - width)):
            span = range(max(0, x - 1), min(100, int(x + width) + 2))
            top = min(own[b] for b in span) - margin            # just below the lower curve of the pair
            bottom = top - height
            clear = bottom > 2 and not (bottom - margin < 90 < top + margin) and all(
                not (bottom - margin < values[b] < top + margin)
                for (m, g), values in data.items() if g != group for b in span)
            if clear:
                candidates.append((abs(x - preferred[group]), x, top))
        if not candidates:
            raise ValueError(f"No clear position for the label of group {group}")
        _, x, top = min(candidates)
        text.set_position((x, top))


@matplotlib.rc_context()
def render(archive=ARCHIVE, output_dir=OUTPUT, *, verbose=False):
    """Save Figure 2 and its plotted CSV from the supplied rankings and return the open figure."""
    data, sizes = curves(minimum_budgets(archive))
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "evidence_groups_plotted.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("method", "evidence_items", "item_budget_pct", "questions", "coverage_pct"))
        for (method, group), values in data.items():
            writer.writerows((method, GROUPS[group].split()[0], b, sizes[group], f"{v:.4f}") for b, v in zip(GRID, values))

    apply_publication_style()
    fig, ax = plt.subplots(figsize=(3.45, 2.53))
    fig.subplots_adjust(left=0.153, right=0.952, bottom=0.265, top=0.931)
    ax.tick_params(pad=2.8)
    ax.grid(axis="y")
    ax.axhline(90, color="#90959A", linestyle=(0, (2, 3)), linewidth=0.7)
    for group in GROUPS:
        for method, (_, color, linestyle) in STYLES.items():
            ax.step(GRID, data[method, group], where="post", color=color, linewidth=1.4, linestyle=linestyle)
    ax.set(xlim=(0, 100), ylim=(0, 102), xticks=(0, 25, 50, 75, 100), yticks=(0, 25, 50, 75, 90, 100),
           xlabel="Item budget (% of page items)", ylabel="Complete evidence coverage (%)")
    place_labels(fig, ax, data)
    handles = [Line2D([], [], color=color, linewidth=1.4, linestyle=linestyle, label=label)
               for label, color, linestyle in STYLES.values()]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.55, 0.005), ncol=2, fontsize=8,
               frameon=False, handlelength=2.2, handletextpad=0.5, columnspacing=1.6)
    fig.savefig(output_dir / "evidence_groups.pdf", metadata={
        "Title": "Complete evidence by number of marked evidence items, FinQA test set",
        "CreationDate": None, "ModDate": None,
    })
    if verbose:
        for group in GROUPS:
            print(GROUPS[group], sizes[group], {m: [round(data[m, group][b], 1) for b in (25, 50, 75)] for m in STYLES})
    return fig


def main():
    plt.close(render(verbose=True))


if __name__ == "__main__":
    main()
