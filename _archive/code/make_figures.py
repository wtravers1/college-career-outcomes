"""
Draft figures for the DATA 303 final project (Plotly).

Inputs : Data/scorecard_clean.csv, Data/field_of_study_clean.csv
Outputs: figures/figN_*.html (interactive)  and  figures/figN_*.png (static, for PDFs)

Run from the FinalProject folder:  python code/make_figures.py
Requires: pip install pandas numpy plotly kaleido
"""
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

schools = pd.read_csv(ROOT / "Data" / "scorecard_clean.csv")
core = schools[schools["HAS_CORE"]].copy()
fos = pd.read_csv(ROOT / "Data" / "field_of_study_clean.csv")

# ---- shared style -----------------------------------------------------------
SECTORS = ["Public", "Private nonprofit", "Private for-profit"]
SECTOR_COLOR = {"Public": "#2a78d6", "Private nonprofit": "#eb6834",
                "Private for-profit": "#1baf7a"}
SECTOR_SYMBOL = {"Public": "circle", "Private nonprofit": "diamond",
                 "Private for-profit": "triangle-up"}   # shape backs up color
QUINTILES = ["Lowest", "Low", "Middle", "High", "Highest"]
QUINTILE_COLOR = dict(zip(QUINTILES, ["#86b6ef", "#5598e7", "#2a78d6", "#1c5cab", "#104281"]))
BANDS = ["<25%", "25-50%", "50-75%", "75-100%"]
TEXT, MUTED, GRID = "#0b0b0b", "#52514e", "#e6e5e0"
SOURCE = "Source: U.S. Department of Education, College Scorecard (June 2026 release)."
HIGHLIGHT = ["William & Mary", "University of Virginia-Main Campus", "Harvard University",
             "Massachusetts Institute of Technology", "Old Dominion University"]
SHORT = {"University of Virginia-Main Campus": "UVA",
         "Massachusetts Institute of Technology": "MIT",
         "Virginia Polytechnic Institute and State University": "Virginia Tech",
         "University of North Carolina at Chapel Hill": "UNC Chapel Hill",
         "University of Michigan-Ann Arbor": "Michigan",
         "University of Southern California": "USC"}


def style(fig, title, subtitle, height=620):
    fig.update_layout(
        title=dict(text=f"<b>{title}</b><br><span style='font-size:14px;color:{MUTED}'>{subtitle}</span>",
                   x=0.01, xanchor="left"),
        template="simple_white", height=height, width=1000,
        font=dict(family="Helvetica, Arial, sans-serif", size=14, color=TEXT),
        margin=dict(l=80, r=40, t=150, b=120), hoverlabel=dict(bgcolor="white", font_size=13),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=1, xanchor="right", title=None),
    )
    fig.update_xaxes(showgrid=False, ticks="outside", linecolor=MUTED)
    fig.update_yaxes(showgrid=True, gridcolor=GRID, ticks="", linecolor=MUTED)
    fig.add_annotation(text=SOURCE, xref="paper", yref="paper", x=0, y=0, yanchor="top", yshift=-75,
                       showarrow=False, xanchor="left", font=dict(size=11, color=MUTED))
    return fig


def save(fig, stem):
    fig.write_html(FIG / f"{stem}.html", include_plotlyjs="cdn")
    try:
        fig.write_image(FIG / f"{stem}.png", scale=2)
    except Exception as e:  # kaleido needs Chrome; HTML still works without it
        print(f"  (PNG skipped for {stem}: {e.__class__.__name__})")
    print(f"  wrote {stem}")


def hover_school(df):
    return np.stack([df["name"], df["state"], df["sector"], df["admission_rate"].fillna(-1),
                     df["grad_rate_6yr"], df["debt_median_completers"]], axis=-1)


HOVER = ("<b>%{customdata[0]}</b> (%{customdata[1]})<br>%{customdata[2]}<br>"
         "Net price: $%{x:,.0f}<br>Median earnings: $%{y:,.0f}<br>"
         "Admission rate: %{customdata[3]:.0%}<br>Grad rate: %{customdata[4]:.0%}<br>"
         "Median debt: $%{customdata[5]:,.0f}<extra></extra>")


def label_schools(fig, df, x, y, names=HIGHLIGHT, **kw):
    for n in names:
        r = df[df["name"] == n]
        if len(r):
            fig.add_annotation(x=r[x].iloc[0], y=r[y].iloc[0], text=SHORT.get(n, n),
                               showarrow=True, arrowhead=0, arrowcolor=MUTED, ax=30, ay=-28,
                               font=dict(size=12, color=TEXT), bgcolor="rgba(255,255,255,0.8)", **kw)


# ---- Fig 1: net price vs earnings, filter by selectivity --------------------
def fig1():
    fig = go.Figure()
    combos = []
    for band in BANDS + ["Not reported"]:
        for s in SECTORS:
            d = core[(core["sector"] == s) &
                     ((core["selectivity"] == band) if band != "Not reported" else core["selectivity"].isna())]
            if d.empty:
                continue
            combos.append(band)
            fig.add_trace(go.Scattergl(
                x=d["net_price"], y=d["earn_median_10yr_after_entry"], mode="markers",
                name=s, legendgroup=s, showlegend=s not in [t.name for t in fig.data],
                marker=dict(size=8, color=SECTOR_COLOR[s], symbol=SECTOR_SYMBOL[s], opacity=0.65,
                            line=dict(width=1, color="white")),
                customdata=hover_school(d), hovertemplate=HOVER))
    buttons = [dict(label="All schools", method="update", args=[{"visible": [True] * len(combos)}])]
    for band in BANDS:
        buttons.append(dict(label=f"Admit {band}", method="update",
                            args=[{"visible": [c == band for c in combos]}]))
    fig.update_layout(updatemenus=[dict(buttons=buttons, direction="down", x=0, xanchor="left",
                                        y=1.02, yanchor="bottom", showactive=True)])
    style(fig, "Paying more is only loosely tied to higher earnings",
          "Each dot is a four-year college. Net price = average annual cost after grants. "
          f"r = {core['net_price'].corr(core['earn_median_10yr_after_entry']):.2f}")
    fig.update_xaxes(title="Average net price per year", tickprefix="$", tickformat=",.0f")
    fig.update_yaxes(title="Median earnings 10 years after entry", tickprefix="$", tickformat=",.0f")
    label_schools(fig, core, "net_price", "earn_median_10yr_after_entry")
    save(fig, "fig1_price_vs_earnings")


# ---- Fig 2: sticker vs net price dumbbell -----------------------------------
def fig2():
    names = ["William & Mary", "University of Virginia-Main Campus",
             "Virginia Polytechnic Institute and State University", "James Madison University",
             "George Mason University", "Old Dominion University", "University of Richmond",
             "Washington and Lee University", "University of North Carolina at Chapel Hill",
             "University of Michigan-Ann Arbor", "Harvard University", "Princeton University",
             "Stanford University", "Massachusetts Institute of Technology", "Duke University",
             "Georgetown University", "Johns Hopkins University", "New York University",
             "Boston University", "University of Southern California"]
    d = schools[schools["name"].isin(names)].sort_values("sticker_cost").copy()
    d["label"] = d["name"].map(lambda n: SHORT.get(n, n))
    fig = go.Figure()
    for _, r in d.iterrows():
        fig.add_shape(type="line", x0=r["net_price"], x1=r["sticker_cost"], y0=r["label"], y1=r["label"],
                      line=dict(color="#c3c2b7", width=2))
    fig.add_trace(go.Scatter(x=d["sticker_cost"], y=d["label"], mode="markers", name="Sticker price",
                             marker=dict(size=11, color="#c3c2b7", line=dict(width=1, color=MUTED)),
                             customdata=d[["sector"]], hovertemplate="<b>%{y}</b><br>%{customdata[0]}<br>Sticker: $%{x:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=d["net_price"], y=d["label"], mode="markers", name="Net price (after grants)",
                             marker=dict(size=11, color="#2a78d6", line=dict(width=1, color="white")),
                             customdata=d[["sector", "earn_median_10yr_after_entry"]],
                             hovertemplate="<b>%{y}</b><br>%{customdata[0]}<br>Net: $%{x:,.0f}"
                                           "<br>Median earnings: $%{customdata[1]:,.0f}<extra></extra>"))
    style(fig, "The sticker price is not what most students pay",
          "Published cost of attendance vs. average net price for aid recipients. Public schools show in-state cost.",
          height=720)
    fig.update_xaxes(title="Cost per year", tickprefix="$", tickformat=",.0f", range=[0, 100000])
    fig.update_yaxes(showgrid=False)
    save(fig, "fig2_sticker_vs_net")


# ---- Fig 3: small multiples by selectivity ----------------------------------
def fig3():
    fig = make_subplots(rows=1, cols=4, shared_yaxes=True, shared_xaxes=True, horizontal_spacing=0.03,
                        subplot_titles=[f"Admit {b}" for b in BANDS])
    for i, band in enumerate(BANDS, start=1):
        d = core[core["selectivity"] == band]
        fig.add_trace(go.Scattergl(x=d["net_price"], y=d["earn_median_10yr_after_entry"], mode="markers",
                                   marker=dict(size=6, color="#2a78d6", opacity=0.45), showlegend=False,
                                   customdata=hover_school(d), hovertemplate=HOVER), row=1, col=i)
        m, b = np.polyfit(d["net_price"], d["earn_median_10yr_after_entry"], 1)
        xs = np.array([d["net_price"].min(), d["net_price"].max()])
        fig.add_trace(go.Scatter(x=xs, y=m * xs + b, mode="lines", line=dict(color=TEXT, width=2),
                                 showlegend=False, hoverinfo="skip"), row=1, col=i)
        fig.add_annotation(text=f"n = {len(d)}<br>{'+' if m >= 0 else '−'}${abs(m) * 10000:,.0f} per extra $10k",
                           xref=f"x{i if i > 1 else ''} domain", yref="y domain", x=0.03, y=0.97,
                           showarrow=False, xanchor="left", font=dict(size=12, color=MUTED))
    style(fig, "Among similarly selective schools, price buys much less",
          "Same data as Figure 1, split by admission rate. Line = linear fit; label = earnings change per extra $10k of net price.",
          height=560)
    fig.update_annotations(selector=dict(text="Admit <25%"), font_size=15)
    fig.update_xaxes(tickprefix="$", tickformat="~s", title=None, range=[0, 70000])
    fig.update_yaxes(tickprefix="$", tickformat=",.0f")
    fig.update_yaxes(title="Median earnings 10 yrs after entry", row=1, col=1)
    fig.add_annotation(text="Average net price per year", xref="paper", yref="paper", x=0.5, y=0, yanchor="top", yshift=-35,
                       showarrow=False, font=dict(size=14))
    save(fig, "fig3_selectivity_panels")


# ---- Fig 4: debt-to-earnings by sector ---------------------------------------
def fig4():
    fig = go.Figure()
    for s in SECTORS:
        d = core[core["sector"] == s]
        fig.add_trace(go.Box(
            x=d["debt_to_earnings"], y=[s] * len(d), name=s, orientation="h",
            boxpoints="all", jitter=0.5, pointpos=0, marker=dict(size=5, color=SECTOR_COLOR[s], opacity=0.45),
            line=dict(color=TEXT, width=1.5), fillcolor="rgba(0,0,0,0)", showlegend=False,
            customdata=np.stack([d["name"], d["debt_median_completers"], d["earn_median_10yr_after_entry"]], axis=-1),
            hovertemplate="<b>%{customdata[0]}</b><br>Debt: $%{customdata[1]:,.0f}<br>"
                          "Earnings: $%{customdata[2]:,.0f}<br>Ratio: %{x:.2f}<extra></extra>"))
        fig.add_annotation(x=d["debt_to_earnings"].median(), y=s, text=f"median {d['debt_to_earnings'].median():.2f}",
                           showarrow=False, yshift=30, font=dict(size=12, color=MUTED))
    style(fig, "For-profit graduates carry the most debt relative to what they earn",
          "Median debt at graduation ÷ median earnings 10 years after entry. Lower is better.", height=480)
    fig.update_xaxes(title="Debt-to-earnings ratio", showgrid=True, gridcolor=GRID)
    fig.update_yaxes(showgrid=False, categoryorder="array", categoryarray=SECTORS[::-1])
    save(fig, "fig4_debt_to_earnings")


# ---- Fig 5: earnings spread by major, cheapest vs. most expensive schools ---
SHORT_MAJOR = {
    "Registered Nursing, Nursing Administration, Nursing Research and Clinical Nursing": "Nursing (RN)",
    "Computer and Information Sciences, General": "Computer & Info. Sciences",
    "Finance and Financial Management Services": "Finance",
    "Accounting and Related Services": "Accounting",
    "Business Administration, Management and Operations": "Business Administration",
    "Political Science and Government": "Political Science",
    "Liberal Arts and Sciences, General Studies and Humanities": "Liberal Arts & General Studies",
    "Sports, Kinesiology, and Physical Education/Fitness": "Kinesiology & Sports",
    "Teacher Education and Professional Development, Specific Levels and Methods": "Teacher Ed. (grade level)",
    "Teacher Education and Professional Development, Specific Subject Areas": "Teacher Ed. (subject area)",
    "English Language and Literature, General": "English",
    "Communication and Media Studies": "Communication & Media",
    "Criminal Justice and Corrections": "Criminal Justice",
    "Psychology, General": "Psychology", "Biology, General": "Biology",
}
CHEAP, PRICEY = "#2a78d6", "#eb6834"


def fig5():
    c = fos[fos["HAS_CORE"]].copy()
    top = c["major"].value_counts()
    c = c[c["major"].isin(top[top >= 300].index)]
    c["label"] = c["major"].map(lambda m: SHORT_MAJOR.get(m, m))
    order = c.groupby("label")["earn_median_5yr_after_grad"].median().sort_values().index.tolist()
    pos = {m: i for i, m in enumerate(order)}
    rng = np.random.default_rng(0)
    y = c["label"].map(pos) + rng.uniform(-0.28, 0.28, len(c))
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=c["earn_median_5yr_after_grad"], y=y, mode="markers", name="One school's program",
        marker=dict(size=5, color="#b9b8b2", opacity=0.55),
        customdata=np.stack([c["name"], c["major"], c["net_price"], c["net_price_quintile"]], axis=-1),
        hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<br>Earnings 5 yrs after grad: $%{x:,.0f}"
                      "<br>Net price: $%{customdata[2]:,.0f} (%{customdata[3]} fifth)<extra></extra>"))
    lo = c[c["net_price_quintile"] == "Lowest"].groupby("label")["earn_median_5yr_after_grad"].median()
    hi = c[c["net_price_quintile"] == "Highest"].groupby("label")["earn_median_5yr_after_grad"].median()
    for m in order:
        fig.add_shape(type="line", x0=lo[m], x1=hi[m], y0=pos[m], y1=pos[m], line=dict(color=TEXT, width=2), layer="above")
    gap = (hi / lo - 1)
    fig.add_trace(go.Scatter(x=[lo[m] for m in order], y=list(range(len(order))), mode="markers",
                             name="Median at cheapest fifth of schools",
                             marker=dict(size=12, color=CHEAP, line=dict(width=2, color="white")),
                             customdata=[[m, gap[m]] for m in order],
                             hovertemplate="<b>%{customdata[0]}</b><br>Cheapest fifth: $%{x:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[hi[m] for m in order], y=list(range(len(order))), mode="markers",
                             name="Median at most expensive fifth",
                             marker=dict(size=12, color=PRICEY, symbol="diamond", line=dict(width=2, color="white")),
                             customdata=[[m, gap[m]] for m in order],
                             hovertemplate="<b>%{customdata[0]}</b><br>Most expensive fifth: $%{x:,.0f}"
                                           "<br>Premium: %{customdata[1]:+.0%}<extra></extra>"))
    for m in order:
        fig.add_annotation(x=1.0, xref="paper", y=pos[m], text=f"{gap[m]:+.0%}", showarrow=False,
                           xanchor="left", xshift=8, font=dict(size=12, color=MUTED))
    fig.add_annotation(x=1.0, xref="paper", y=len(order) - 0.3, text="<b>premium</b>", showarrow=False,
                       xanchor="left", xshift=4, yanchor="bottom", font=dict(size=12, color=MUTED))
    style(fig, "What you study matters more than where you study it",
          "Gray dots = one school's program. The price premium is large in business and computing, small in engineering, teaching and the arts.",
          height=1000)
    fig.update_yaxes(tickvals=list(range(len(order))), ticktext=order, showgrid=False,
                     range=[-0.7, len(order) - 0.3])
    fig.update_xaxes(title="Median earnings 5 years after graduation", tickprefix="$", tickformat=",.0f",
                     showgrid=True, gridcolor=GRID, range=[20000, 200000])
    fig.update_layout(margin=dict(l=220, r=80))
    save(fig, "fig5_major_spread")


if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5):
        f()
