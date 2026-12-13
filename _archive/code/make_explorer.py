"""
Build the interactive "Find your school and major" explorer (Figure 6).

Inputs : Data/scorecard_clean.csv, Data/field_of_study_clean.csv
Output : figures/fig6_school_major_explorer.html  (self-contained page; loads Plotly.js from CDN)

Run from the FinalProject folder:  python code/make_explorer.py
Add --offline to embed Plotly.js in the file (bigger, but works without internet).
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "fig6_school_major_explorer.html"

schools = pd.read_csv(ROOT / "Data" / "scorecard_clean.csv")
fos = pd.read_csv(ROOT / "Data" / "field_of_study_clean.csv")

# Schools shown anywhere in the explorer: complete core data, or at least one program.
keep = schools[schools["HAS_CORE"] | schools["unitid"].isin(fos["unitid"])].copy()
keep["label"] = keep["name"] + " (" + keep["state"] + ")"
keep = keep.sort_values("label").reset_index(drop=True)
sidx = {u: i for i, u in enumerate(keep["unitid"])}


def num(x, nd=0):
    return None if pd.isna(x) else round(float(x), nd)


school_rows = [[r.label, r.sector, num(r.net_price), num(r.earn_median_10yr_after_entry),
                num(r.admission_rate, 3), num(r.debt_median_completers)]
               for r in keep.itertuples()]

majors = sorted(fos["major"].unique())
midx = {m: i for i, m in enumerate(majors)}
prog = fos[fos["unitid"].isin(sidx)]
prog_rows = [[midx[r.major], sidx[r.unitid], num(r.earn_median_5yr_after_grad),
              num(r.debt_median_completers), num(r.earn_national_major_median_5yr)]
             for r in prog.itertuples()]

data = json.dumps({"schools": school_rows, "majors": majors, "programs": prog_rows},
                  separators=(",", ":"))

if "--offline" in sys.argv:
    import plotly
    js = (Path(plotly.__file__).parent / "package_data" / "plotly.min.js").read_text()
    plotly_tag = f"<script>{js}</script>"
else:
    plotly_tag = '<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>'

html = (Path(__file__).with_name("explorer_template.html").read_text()
        .replace("<!--PLOTLY-->", plotly_tag).replace("/*DATA*/null", data))
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(f"Wrote {OUT.name}: {len(school_rows)} schools, {len(majors)} majors, "
      f"{len(prog_rows)} programs ({OUT.stat().st_size / 1e6:.1f} MB)")
