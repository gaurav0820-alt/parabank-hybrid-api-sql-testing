"""Shared chart styling for the README charts (light surface, recessive axes, thin bars)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

SURFACE = "#ffffff"
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"
BLUE = "#257de0"     # series 1
ORANGE = "#f47230"   # series 2


def _base(ax, title, subtitle):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=TEXT_2, length=0, labelsize=10)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_axisbelow(True)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=TEXT, pad=26)
    ax.text(0, 1.02, subtitle, transform=ax.transAxes, fontsize=9.5, color=TEXT_2)


def hbar(path, labels, values, title, subtitle, xlabel="Number of tests"):
    """Single-series horizontal bar chart, largest at the top, value at each bar end."""
    pairs = sorted(zip(labels, values), key=lambda p: p[1])
    labels, values = [p[0] for p in pairs], [p[1] for p in pairs]
    fig, ax = plt.subplots(figsize=(8, 0.48 * len(labels) + 1.6), dpi=150, facecolor=SURFACE)
    bars = ax.barh(labels, values, color=BLUE, height=0.55)
    _base(ax, title, subtitle)
    for bar, value in zip(bars, values):
        ax.text(bar.get_width() + max(values) * 0.012, bar.get_y() + bar.get_height() / 2,
                str(value), va="center", fontsize=9.5, color=TEXT)
    ax.set_xlim(0, max(values) * 1.12)
    ax.set_xlabel(xlabel, color=TEXT_2, fontsize=9.5)
    ax.tick_params(axis="y", colors=TEXT, labelsize=10)
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def stacked_hbar(path, labels, first, second, names, title, subtitle):
    """Two-series stacked horizontal bars (series 1 blue, series 2 orange) with totals."""
    order = sorted(range(len(labels)), key=lambda i: first[i] + second[i])
    labels = [labels[i] for i in order]
    first = [first[i] for i in order]
    second = [second[i] for i in order]
    fig, ax = plt.subplots(figsize=(8, 0.48 * len(labels) + 1.9), dpi=150, facecolor=SURFACE)
    ax.barh(labels, first, color=BLUE, height=0.55, label=names[0], edgecolor=SURFACE, linewidth=1.5)
    ax.barh(labels, second, left=first, color=ORANGE, height=0.55, label=names[1],
            edgecolor=SURFACE, linewidth=1.5)
    _base(ax, title, subtitle)
    totals = [a + b for a, b in zip(first, second)]
    for y, (a, total) in enumerate(zip(first, totals)):
        ax.text(total + max(totals) * 0.012, y, f"{total}  ({a} automated)", va="center",
                fontsize=9, color=TEXT)
    ax.set_xlim(0, max(totals) * 1.32)
    ax.set_xlabel("Number of test cases", color=TEXT_2, fontsize=9.5)
    ax.tick_params(axis="y", colors=TEXT, labelsize=10)
    ax.legend(loc="lower right", frameon=False, fontsize=9.5, labelcolor=TEXT)
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)
