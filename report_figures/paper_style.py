"""Matplotlib style for the FinQA report at IEEE single- and double-column widths.

Design source: Chen Liu's figures4papers, scientific-figure-making (daa2833),
https://github.com/ChenLiu-1996/figures4papers/tree/daa2833/scientific-figure-making
(CC BY-NC 4.0). The method mapping and final-size typography are specific to this paper.
"""
import matplotlib as mpl
from matplotlib import font_manager


INK = "#272727"
METHOD_COLORS = {
    "tfidf": "#0F4D92", "minilm": "#B64342", "qwen": "#33764C",
    "hybrid": "#875180", "reference": "#33787F",
    "centroid": "#5E5E5E", "uniform": "#707070",
}
METHOD_FILLS = {"tfidf": "#B9CEE5", "minilm": "#F6CFCB", "qwen": "#AADCA9"}
METHOD_HATCHES = {"tfidf": "", "minilm": "//", "qwen": ".."}
COMPARISON_DASH = (0, (4.2, 2))


def apply_publication_style():
    """Use print-size units. Call inside a plot's local rc_context."""
    # Bind a concrete family so notebook PNGs and inline PDF exports agree
    # even when a caller saves the returned Figure outside this rc_context.
    preferred = font_manager.FontProperties(family=["Arial", "Helvetica", "DejaVu Sans"])
    family = font_manager.FontProperties(fname=font_manager.findfont(preferred)).get_name()
    mpl.rcParams.update({
        "font.family": family,
        "font.size": 8.5, "text.color": INK,
        "axes.labelcolor": INK, "axes.labelsize": 8.5, "axes.labelpad": 3.5,
        "axes.titlesize": 9.8, "axes.titleweight": "bold", "axes.titlecolor": INK,
        "axes.edgecolor": INK, "axes.linewidth": .80, "axes.axisbelow": True,
        "axes.spines.top": False, "axes.spines.right": False,
        "xtick.color": INK, "ytick.color": INK, "xtick.labelsize": 8, "ytick.labelsize": 8,
        "xtick.major.width": .75, "ytick.major.width": .75,
        "xtick.major.size": 3, "ytick.major.size": 3,
        "grid.color": "#D8D8D8", "grid.linewidth": .45, "legend.frameon": False,
        "legend.fontsize": 8, "hatch.linewidth": .45,
        "figure.facecolor": "white", "savefig.facecolor": "white", "pdf.fonttype": 42,
        "svg.fonttype": "none",
    })


def set_panel_title(ax, letter, title):
    ax.set_title(f"{letter}   {title}", loc="left", pad=9)
