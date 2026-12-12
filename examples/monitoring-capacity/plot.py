"""Render the study figure from committed outputs (requires matplotlib)."""

import csv
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
mpl.rcParams.update(
    {
        "svg.hashsalt": "evidence-v1",
        "svg.fonttype": "path",
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.edgecolor": "#c4ccca",
        "axes.labelcolor": "#263a3d",
        "text.color": "#192e32",
        "xtick.color": "#45585c",
        "ytick.color": "#45585c",
    }
)
TEAL = "#08796d"
BLUE = "#315e91"
RUST = "#a2472b"


with (HERE / "summary.csv").open() as file:
    data = list(csv.DictReader(file))
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.0, 4.65), gridspec_kw={"width_ratios": [1, 1.35]})
fig.subplots_adjust(left=0.085, right=0.965, bottom=0.22, top=0.74, wspace=0.40)
fig.suptitle(
    "How many input sectors can an analyst monitor?",
    x=0.035,
    y=0.975,
    ha="left",
    fontsize=19,
    fontweight="bold",
)
fig.text(
    0.035,
    0.868,
    "US industry input requirements  /  360 industry-years  /  next-year evaluation, 2000-2023",
    fontsize=10,
)
base = [r for r in data if r["rule"] == "last year"]
ax.bar(
    [1, 2, 3],
    [100 * float(r["mean_captured_share"]) for r in base],
    color=TEAL,
    width=0.52,
    zorder=3,
)
for i, r in enumerate(base, 1):
    y = 100 * float(r["mean_captured_share"])
    ax.text(i, y + 2, f"{y:.1f}%", ha="center", fontweight="bold", fontsize=10)
ax.set(
    title="Share tracked using last year's ranking",
    ylim=(0, 85),
    xticks=[1, 2, 3],
    xlabel="Available monitoring slots",
    ylabel="Cross-input coefficient share (%)",
)
for policy, color, mark in [
    ("last year", TEAL, "o"),
    ("three-year mean", BLUE, "s"),
    ("minimax regret", RUST, "^"),
]:
    part = [r for r in data if r["rule"] == policy]
    bx.plot(
        [1, 2, 3],
        [10000 * float(r["mean_gap_per_dollar"]) for r in part],
        marker=mark,
        label=policy,
        color=color,
        linewidth=2,
        markersize=7,
    )
bx.set(
    title="Shortfall from hindsight's best basket",
    xticks=[1, 2, 3],
    xlabel="Available monitoring slots",
    ylabel="Mean gap (basis points of output)",
    ylim=(0, 16),
)
bx.legend(fontsize=8, frameon=False, loc="lower left", ncols=1)
for a in [ax, bx]:
    a.title.set_fontsize(11)
    a.title.set_weight("bold")
    a.spines[["top", "right", "left"]].set_visible(False)
    a.grid(axis="y", color="#dce4e2", linewidth=0.7)
    a.set_axisbelow(True)
fig.text(
    0.035,
    0.035,
    "Source: U.S. Bureau of Economic Analysis, 2023 direct-requirements workbook. One "
    "basis point equals 0.0001 per dollar of output.",
    fontsize=8,
)
output = HERE / "capacity.svg"
fig.savefig(output, metadata={"Date": None})
title = "Past sector rankings under a monitoring budget"
description = (
    "Using the last year ranking, one, two and three slots capture 36.0, 57.6 "
    "and 72.4 percent of cross-sector input coefficients. The right panel "
    "compares hindsight gaps across three rules. "
)
svg = output.read_text().replace(
    "<svg ", '<svg role="img" aria-labelledby="chart-title chart-desc" ', 1
)
end = svg.index(">", svg.index("<svg ")) + 1
labels = (
    f'<title id="chart-title">{title}</title>\n<desc id="chart-desc">{description.strip()}</desc>\n'
)
svg = svg[:end] + "\n" + labels + svg[end:]
output.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n")
