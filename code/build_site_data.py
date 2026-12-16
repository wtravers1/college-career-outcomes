"""Export the cleaned College Scorecard data into a compact JavaScript file for the website.

Run from the FinalProject folder (after the two cleaning scripts):
    python code/build_site_data.py
Writes site/data/site_data.js, which site/index.html loads.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "data" / "site_data.js"

schools = pd.read_csv(ROOT / "Data/cleaned/scorecard_clean.csv")
programs = pd.read_csv(ROOT / "Data/cleaned/field_of_study_clean.csv")
programs["unitid"] = programs["unitid"].astype(int)

SECTORS = ["Public", "Private nonprofit", "Private for-profit"]

# Shorter names for long official major titles (same as the notebook)
SHORT_NAMES = {
    "Registered Nursing, Nursing Administration, Nursing Research and Clinical Nursing": "Nursing",
    "Computer and Information Sciences, General": "Computer & Info Sciences",
    "Finance and Financial Management Services": "Finance",
    "Accounting and Related Services": "Accounting",
    "Business Administration, Management and Operations": "Business Administration",
    "Political Science and Government": "Political Science",
    "Liberal Arts and Sciences, General Studies and Humanities": "Liberal Arts",
    "Sports, Kinesiology, and Physical Education/Fitness": "Kinesiology",
    "Teacher Education and Professional Development, Specific Levels and Methods": "Teaching (Grade Level)",
    "Teacher Education and Professional Development, Specific Subject Areas": "Teaching (Subject Area)",
    "Communication and Media Studies": "Communication & Media",
    "Criminal Justice and Corrections": "Criminal Justice",
    "English Language and Literature, General": "English",
    "Psychology, General": "Psychology",
    "Biology, General": "Biology",
    "Fine and Studio Arts": "Fine Arts",
}


def num(x, digits=None):
    """NaN -> None so it becomes null in JSON; optionally round."""
    if pd.isna(x):
        return None
    x = float(x)
    return round(x, digits) if digits is not None else int(round(x))


# Schools that appear in either figure set (core institution data or at least one program)
keep_ids = set(schools.loc[schools["HAS_CORE"], "unitid"]) | set(programs["unitid"])
sch = (
    schools[schools["unitid"].isin(keep_ids)].sort_values("name").reset_index(drop=True)
)

# Add city/state to names shared by more than one school (e.g. "Lincoln University")
dup = sch["name"].duplicated(keep=False)
sch["label"] = np.where(
    dup, sch["name"] + " (" + sch["city"] + ", " + sch["state"] + ")", sch["name"]
)
id_to_idx = {uid: i for i, uid in enumerate(sch["unitid"])}

QCOLS = [f"net_price_income_q{q}" for q in range(1, 6)]
school_rows = []
for _, r in sch.iterrows():
    school_rows.append(
        [
            r["label"],
            r["state"],
            SECTORS.index(r["sector"]) if r["sector"] in SECTORS else None,
            bool(r["HAS_CORE"]),
            num(r["net_price"]),
            num(r["sticker_cost"]),
            num(r["earn_median_10yr_after_entry"]),
            num(r["sat_avg"]),
            num(r["pct_pell"], 4),
            num(r["admission_rate"], 4),
            [num(r[c]) for c in QCOLS],
        ]
    )

# Majors: national median and short display name
majors = sorted(programs["major"].unique())
major_idx = {m: i for i, m in enumerate(majors)}
nat = programs.groupby("major")["earn_national_major_median_5yr"].first()
major_rows = [[SHORT_NAMES.get(m, m), m, num(nat[m])] for m in majors]

program_rows = [
    [
        id_to_idx[r.unitid],
        major_idx[r.major],
        num(r.earn_median_5yr_after_grad),
        num(r.debt_median_completers),
    ]
    for r in programs.itertuples()
]

# Figure 4A: median net price by income bracket within each sector (core schools)
core = sch[sch["HAS_CORE"]]
sector_quintiles = {
    s: [num(core.loc[core["sector"] == s, c].median()) for c in QCOLS] for s in SECTORS
}

# Figure 5: correlation and least-squares line for each predictor vs. 10-year earnings
predictors = {
    "net_price": "net_price",
    "sticker": "sticker_cost",
    "sat": "sat_avg",
    "pell": "pct_pell",
}
fits = {}
for key, col in predictors.items():
    d = core[[col, "earn_median_10yr_after_entry"]].dropna()
    slope, intercept = np.polyfit(d[col], d["earn_median_10yr_after_entry"], 1)
    fits[key] = {
        "r": round(float(d[col].corr(d["earn_median_10yr_after_entry"])), 2),
        "n": int(len(d)),
        "slope": float(slope),
        "intercept": float(intercept),
        "xmin": float(d[col].quantile(0.005)),
        "xmax": float(d[col].quantile(0.995)),
    }

data = {
    "sectors": SECTORS,
    "schools": school_rows,
    "majors": major_rows,
    "programs": program_rows,
    "sectorQuintiles": sector_quintiles,
    "fits": fits,
    "source": "U.S. Department of Education, College Scorecard (data updated June 10, 2026)",
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(
    "window.SITE_DATA = " + json.dumps(data, separators=(",", ":")) + ";\n",
    encoding="utf-8",
)
print(
    f"Wrote {OUT} ({OUT.stat().st_size / 1e6:.1f} MB): "
    f"{len(school_rows)} schools, {len(major_rows)} majors, {len(program_rows)} programs"
)
for k, f in fits.items():
    print(f"  {k}: r = {f['r']} (n = {f['n']})")
