"""
Build the three linked interactive figures (one page, one school + major input).

  Figure 1  Scatter    net price vs. median earnings, every four-year college   (scorecard_clean.csv)
  Figure 2  Bar chart  typical earnings by major, middle 50% of schools          (field_of_study_clean.csv)
  Figure 3  Histogram  the selected major's earnings at every school             (field_of_study_clean.csv)

Inputs : Data/scorecard_clean.csv, Data/field_of_study_clean.csv
Output : figures/college_payoff_interactive.html

Run from the FinalProject folder:  python code/make_interactive.py
Add --offline to embed Plotly.js in the file (bigger, but works without internet).
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "college_payoff_interactive.html"
TOP_MAJOR_MIN_SCHOOLS = 300   # majors offered (with earnings data) at 300+ schools appear in Figure 2

schools = pd.read_csv(ROOT / "Data" / "scorecard_clean.csv")
fos = pd.read_csv(ROOT / "Data" / "field_of_study_clean.csv")

keep = schools[schools["HAS_CORE"] | schools["unitid"].isin(fos["unitid"])].copy()
keep["label"] = keep["name"] + " (" + keep["state"] + ")"
keep = keep.sort_values("label").reset_index(drop=True)
sidx = {u: i for i, u in enumerate(keep["unitid"])}


def num(x, nd=0):
    return None if pd.isna(x) else round(float(x), nd)


school_rows = [[r.label, r.sector, num(r.net_price), num(r.earn_median_10yr_after_entry)]
               for r in keep.itertuples()]

# Short display names for long CIP titles
SHORT = {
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
    "Communication and Media Studies": "Communication & Media",
    "Criminal Justice and Corrections": "Criminal Justice",
}


def short(m):
    if m in SHORT:
        return SHORT[m]
    m = m.replace(", General", "")
    return m if len(m) <= 34 else m[:33] + "…"


g = fos.groupby("major")["earn_median_5yr_after_grad"]
stats = pd.DataFrame({"n": g.size(), "p25": g.quantile(0.25), "p75": g.quantile(0.75),
                      "nat": fos.groupby("major")["earn_national_major_median_5yr"].first(),
                      "med": g.median()})
stats["nat"] = stats["nat"].fillna(stats["med"])
majors = sorted(stats.index)
midx = {m: i for i, m in enumerate(majors)}
major_rows = [[m, short(m), int(stats.loc[m, "n"]), num(stats.loc[m, "nat"]),
               num(stats.loc[m, "p25"]), num(stats.loc[m, "p75"])] for m in majors]
top = [midx[m] for m in stats[stats["n"] >= TOP_MAJOR_MIN_SCHOOLS].index]

prog = fos[fos["unitid"].isin(sidx)]
prog_rows = [[midx[r.major], sidx[r.unitid], num(r.earn_median_5yr_after_grad)] for r in prog.itertuples()]

data = json.dumps({"schools": school_rows, "majors": major_rows, "top": top, "programs": prog_rows},
                  separators=(",", ":"))

if "--offline" in sys.argv:
    import plotly
    js = (Path(plotly.__file__).parent / "package_data" / "plotly.min.js").read_text()
    plotly_tag = f"<script>{js}</script>"
else:
    plotly_tag = '<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>'

html = (Path(__file__).with_name("interactive_template.html").read_text()
        .replace("<!--PLOTLY-->", plotly_tag).replace("/*DATA*/null", data))
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(f"Wrote {OUT.name}: {len(school_rows)} schools, {len(majors)} majors "
      f"({len(top)} in Figure 2), {len(prog_rows)} programs ({OUT.stat().st_size / 1e6:.1f} MB)")
