"""
Static versions of the three final figures (for slides and the progress report).

  fig1_price_vs_earnings.png   scatter    net price vs. median earnings, every four-year college
  fig2_earnings_by_major.png   box plot   earnings 5 yrs after graduation by major, across schools
  fig3_major_distribution.png  histogram  one major's earnings at every school

Each figure highlights one example school/major (EXAMPLE_SCHOOL, EXAMPLE_MAJOR below)
to show how the interactive version will mark "where you land."

Inputs : Data/scorecard_clean.csv, Data/field_of_study_clean.csv
Outputs: figures/final/*.png  (13.33 x 7.5 in, 16:9 for slides)

Run from the FinalProject folder:  python code/make_static_figures.py
Requires: pandas, numpy, matplotlib
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "final"
OUT.mkdir(parents=True, exist_ok=True)

EXAMPLE_SCHOOL = "William & Mary"
EXAMPLE_MAJOR = "Economics"

schools = pd.read_csv(ROOT / "Data" / "scorecard_clean.csv")
core = schools[schools["HAS_CORE"]].copy()
fos = pd.read_csv(ROOT / "Data" / "field_of_study_clean.csv")

# ---- style ------------------------------------------------------------------
available = {f.name for f in font_manager.fontManager.ttflist}
FONT = next((f for f in ["Arial", "Liberation Sans", "Helvetica", "DejaVu Sans"] if f in available), "sans-serif")
INK, INK2, MUTED, GRID = "#1a1a1a", "#555555", "#8c8c8c", "#e3e3e3"
SECTOR_STYLE = {  # color + marker shape, so sectors don't rely on color alone
    "Public": ("#2a78d6", "o"),
    "Private nonprofit": ("#eb6834", "D"),
    "Private for-profit": ("#1baf7a", "^"),
}
SOURCE = "Source: U.S. Department of Education, College Scorecard (June 2026). Earnings cover federal financial aid recipients."

plt.rcParams.update({
    "font.family": FONT, "font.size": 13, "text.color": INK,
    "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK, "axes.labelsize": 13,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 12, "ytick.labelsize": 12,
    "figure.dpi": 100, "savefig.dpi": 200,
})


def money(ax, axis="x", step_k=None):
    fmt = plt.FuncFormatter(lambda v, _: f"${v / 1000:,.0f}k" if v else "$0")
    (ax.xaxis if axis == "x" else ax.yaxis).set_major_formatter(fmt)


def header(fig, title, subtitle):
    fig.text(0.055, 0.945, title, fontsize=21, fontweight="bold", ha="left", va="top")
    fig.text(0.055, 0.885, subtitle, fontsize=13.5, color=INK2, ha="left", va="top")
    fig.text(0.055, 0.03, SOURCE, fontsize=10, color=MUTED, ha="left", va="bottom")


def save(fig, name):
    fig.savefig(OUT / name, facecolor="white")
    plt.close(fig)
    print("  wrote", name)


# ---- Figure 1: scatter -------------------------------------------------------
def fig1():
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.09, right=0.97, top=0.80, bottom=0.13)
    for sector, (color, marker) in SECTOR_STYLE.items():
        d = core[core["sector"] == sector]
        ax.scatter(d["net_price"], d["earn_median_10yr_after_entry"], s=26, c=color, marker=marker,
                   alpha=0.55, linewidths=0.4, edgecolors="white", label=f"{sector} ({len(d):,})", zorder=2)

    # a few reference schools in gray, the example school in black
    refs = {"Massachusetts Institute of Technology": ("MIT", (8, 6)),
            "Harvard University": ("Harvard", (8, 4)),
            "University of Virginia-Main Campus": ("UVA", (-10, 10))}
    for name, (lab, off) in refs.items():
        r = core[core["name"] == name].iloc[0]
        ax.annotate(lab, (r["net_price"], r["earn_median_10yr_after_entry"]), xytext=off,
                    textcoords="offset points", fontsize=11, color=INK2, ha="left" if off[0] > 0 else "right")
    r = core[core["name"] == EXAMPLE_SCHOOL].iloc[0]
    ax.scatter(r["net_price"], r["earn_median_10yr_after_entry"], s=260, marker="*", c=INK,
               edgecolors="white", linewidths=1.2, zorder=4)
    ax.annotate(f"{EXAMPLE_SCHOOL}\n\\${r['net_price']:,.0f} net price, \\${r['earn_median_10yr_after_entry']:,.0f} earnings",
                (r["net_price"], r["earn_median_10yr_after_entry"]), xytext=(22500, 101000), textcoords="data",
                fontsize=11.5, fontweight="bold", ha="left", va="bottom",
                bbox=dict(boxstyle="square,pad=0.25", fc="white", ec="none", alpha=0.85),
                arrowprops=dict(arrowstyle="-", color=INK, lw=1, shrinkB=9, relpos=(0, 0)))

    r_val = core["net_price"].corr(core["earn_median_10yr_after_entry"])
    ax.set_xlim(0, 70000); ax.set_ylim(15000, 175000)
    money(ax, "x"); money(ax, "y")
    ax.set_xlabel("Average net price per year (after grants)")
    ax.set_ylabel("Median earnings 10 years after enrolling")
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    leg = ax.legend(loc="upper right", frameon=False, fontsize=12, handletextpad=0.3, markerscale=1.6)
    for h in leg.legend_handles:
        h.set_alpha(0.9)
    header(fig, "Paying more for college is only loosely tied to earning more",
           f"Each point is one four-year college (n = {len(core):,}). Correlation between net price and earnings: r = {r_val:.2f}.")
    save(fig, "fig1_price_vs_earnings.png")


# ---- Figure 2: box plot by major ----------------------------------------------
SHORT = {
    "Registered Nursing, Nursing Administration, Nursing Research and Clinical Nursing": "Nursing",
    "Computer and Information Sciences, General": "Computer & Information Sciences",
    "Finance and Financial Management Services": "Finance",
    "Accounting and Related Services": "Accounting",
    "Business Administration, Management and Operations": "Business Administration",
    "Political Science and Government": "Political Science",
    "Liberal Arts and Sciences, General Studies and Humanities": "Liberal Arts & General Studies",
    "Sports, Kinesiology, and Physical Education/Fitness": "Kinesiology & Sports",
    "Teacher Education and Professional Development, Specific Levels and Methods": "Teacher Ed. (grade level)",
    "Teacher Education and Professional Development, Specific Subject Areas": "Teacher Ed. (subject area)",
    "Communication and Media Studies": "Communication & Media",
    "Criminal Justice and Corrections": "Criminal Justice",
    "English Language and Literature, General": "English",
    "Psychology, General": "Psychology", "Biology, General": "Biology",
    "Fine and Studio Arts": "Fine & Studio Arts",
}


def fig2():
    counts = fos["major"].value_counts()
    majors = counts[counts >= 300].index
    med = fos[fos["major"].isin(majors)].groupby("major")["earn_median_5yr_after_grad"].median().sort_values()
    order = list(med.index)                                   # lowest median at bottom
    data = [fos.loc[fos["major"] == m, "earn_median_5yr_after_grad"].values for m in order]

    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.215, right=0.95, top=0.82, bottom=0.12)
    bp = ax.boxplot(data, orientation="horizontal", whis=(10, 90), showfliers=False, widths=0.62,
                    patch_artist=True, medianprops=dict(color=INK, lw=1.8),
                    whiskerprops=dict(color="#9a9a9a", lw=1.1), capprops=dict(color="#9a9a9a", lw=1.1),
                    boxprops=dict(lw=0))
    for m, box in zip(order, bp["boxes"]):
        box.set_facecolor("#2a78d6" if m == EXAMPLE_MAJOR else "#c6dbf3")
    if EXAMPLE_MAJOR in order:  # keep the median line visible on the dark box
        bp["medians"][order.index(EXAMPLE_MAJOR)].set_color("white")

    labels = [SHORT.get(m, m) for m in order]
    ax.set_yticks(range(1, len(order) + 1), labels)
    for t, m in zip(ax.get_yticklabels(), order):
        if m == EXAMPLE_MAJOR:
            t.set_fontweight("bold"); t.set_color(INK)
    # schools reporting, right margin
    for i, m in enumerate(order, start=1):
        ax.text(1.005, i, f"{counts[m]:,}", transform=ax.get_yaxis_transform(), fontsize=10, color=MUTED, va="center")
    ax.text(1.005, len(order) + 0.9, "schools", transform=ax.get_yaxis_transform(), fontsize=10, color=MUTED, va="center")

    # example school
    ex = fos[(fos["name"] == EXAMPLE_SCHOOL) & (fos["major"] == EXAMPLE_MAJOR)]
    if len(ex) and EXAMPLE_MAJOR in order:
        y, x = order.index(EXAMPLE_MAJOR) + 1, ex["earn_median_5yr_after_grad"].iloc[0]
        ax.scatter(x, y, marker="D", s=70, c=INK, edgecolors="white", linewidths=1.2, zorder=5)
        ax.annotate(f"{EXAMPLE_SCHOOL}: \\${x:,.0f}", (x, y), xytext=(10, -3), textcoords="offset points",
                    fontsize=11, fontweight="bold", va="top")

    ax.set_xlim(20000, 180000); money(ax, "x")
    ax.set_xlabel("Median earnings 5 years after graduating (one value per school)")
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    header(fig, "Your major sets the range; your school sets where you land in it",
           "Each box covers the middle 50% of schools offering that major; whiskers run from the 10th to the 90th percentile.")
    save(fig, "fig2_earnings_by_major.png")


# ---- Figure 3: histogram for one major ---------------------------------------
def fig3():
    d = fos[fos["major"] == EXAMPLE_MAJOR]
    vals = d["earn_median_5yr_after_grad"].values
    you = d.loc[d["name"] == EXAMPLE_SCHOOL, "earn_median_5yr_after_grad"].iloc[0]
    nat = d["earn_national_major_median_5yr"].iloc[0]
    pct = (vals < you).sum() / (len(vals) - 1)

    bins = np.arange(np.floor(vals.min() / 5000) * 5000, vals.max() + 5000, 5000)
    counts, edges = np.histogram(vals, bins=bins)
    centers = (edges[:-1] + edges[1:]) / 2

    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.subplots_adjust(left=0.08, right=0.97, top=0.80, bottom=0.13)
    colors = ["#9ec5f4" if c < you else "#d4d4d4" for c in centers]
    ax.bar(centers, counts, width=4600, color=colors, zorder=2)

    top = counts.max()
    ax.axvline(nat, color=INK2, lw=1.3, ls=(0, (3, 3)), zorder=3)
    ax.text(nat - 1200, top * 1.25, f"National median\n\\${nat:,.0f}", ha="right", va="top", fontsize=11, color=INK2)
    ax.axvline(you, color=INK, lw=2.2, zorder=4)
    ax.text(you + 1200, top * 1.25, f"{EXAMPLE_SCHOOL}\n\\${you:,.0f}", ha="left", va="top",
            fontsize=12, fontweight="bold")
    ax.text(vals.min() + 3000, top * 0.62, f"{pct:.0%} of schools\nearn less than\n{EXAMPLE_SCHOOL}",
            ha="left", fontsize=12, color="#2a62a8")

    ax.set_ylim(0, top * 1.28)
    money(ax, "x")
    ax.set_xlabel(f"Median earnings of {EXAMPLE_MAJOR.lower()} graduates, 5 years after graduating")
    ax.set_ylabel("Number of schools")
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    header(fig, f"Where one school's {EXAMPLE_MAJOR.lower()} graduates land among {len(vals)} schools",
           f"Each bar counts schools in a $5,000 earnings range. Blue bars are schools whose graduates earn less than {EXAMPLE_SCHOOL}'s.")
    save(fig, "fig3_major_distribution.png")


if __name__ == "__main__":
    fig1(); fig2(); fig3()
