"""Draw the README charts from the query results."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RESULTS, CHARTS = ROOT / "results", ROOT / "charts"
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e4e4e4"
SOURCE = "Source: GOV.UK Gender Pay Gap Service, data to June 2022"

plt.rcParams.update({
    "font.size": 11, "text.color": INK, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID,
    "axes.spines.top": False, "axes.spines.right": False,
})


def finish(fig, ax, title, subtitle, name):
    fig.text(0.02, 0.965, title, fontsize=15, fontweight="bold", va="top")
    fig.text(0.02, 0.965 - 0.38 / fig.get_figheight(), subtitle, fontsize=11, color=MUTED, va="top")
    fig.text(0.02, 0.015, SOURCE, fontsize=9, color=MUTED)
    ax.tick_params(length=0)
    CHARTS.mkdir(exist_ok=True)
    fig.savefig(CHARTS / name, dpi=160, facecolor="white")
    plt.close(fig)


def trend():
    everyone = pd.read_csv(RESULTS / "01_trend.csv")
    same = pd.read_csv(RESULTS / "02_trend_same_employers.csv")
    fig, ax = plt.subplots(figsize=(9, 5.4))
    fig.subplots_adjust(left=0.08, right=0.77, top=0.8, bottom=0.14)
    lines = [(same, BLUE, "Same employers\nevery year", 9), (everyone, ORANGE, "All employers", -16)]
    for df, colour, label, offset in lines:
        ax.plot(df["year"], df["median_gap"], color=colour, lw=2, marker="o", ms=8,
                mec="white", mew=2)
        for i in (0, len(df) - 1):
            ax.annotate(f"{df['median_gap'][i]:.1f}%", (df["year"][i], df["median_gap"][i]),
                        xytext=(0, offset), textcoords="offset points", ha="center")
        y = df["median_gap"].iloc[-1] + (0.25 if colour == BLUE else -0.25)
        ax.text(2022.42, y, label, va="center")
        ax.plot(2022.34, y, marker="o", color=colour, ms=6, clip_on=False)
    ax.set_xlim(2017.8, 2022.2)
    ax.set_ylim(8, 12)
    ax.set_xticks(range(2018, 2023))
    ax.set_yticks(range(8, 13), [f"{v}%" for v in range(8, 13)])
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    finish(fig, ax, "Like for like, the pay gap has narrowed since 2018",
           "Median hourly pay gap at the typical employer, by year due (axis starts at 8%)",
           "trend.png")


def bars(labels, values, title, subtitle, name, height):
    fig, ax = plt.subplots(figsize=(9, height))
    fig.subplots_adjust(left=0.25, right=0.94, top=0.86 if height > 6 else 0.8, bottom=0.08)
    ax.barh(labels, values, color=BLUE, height=0.65)
    for i, v in enumerate(values):
        ax.text(v + max(values) * 0.012, i, f"{v:.1f}%", va="center")
    ax.invert_yaxis()
    ax.set_xlim(0, max(values) * 1.1)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    finish(fig, ax, title, subtitle, name)


def main():
    trend()
    s = pd.read_csv(RESULTS / "03_sector.csv")
    bars(s["sector"], s["median_gap"], "Construction and finance have the widest gaps",
         "Median hourly pay gap at the typical employer, 2022, sectors with 50+ employers",
         "sector.png", 7.6)
    q = pd.read_csv(RESULTS / "04_pay_quartiles.csv").iloc[0]
    bars(["Lowest paid quarter", "Lower middle", "Upper middle", "Highest paid quarter"],
         q.tolist(), "Women's share falls as pay rises",
         "Average share of employees who are women in each pay quarter, 2022",
         "quartiles.png", 4.2)


if __name__ == "__main__":
    main()
