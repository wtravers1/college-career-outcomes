"""Turn the cleaned College Scorecard data into the data file the website uses.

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

# Shorter names for long official major titles (same as the notebook)
short_names = {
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
programs["major_short"] = programs["major"].map(lambda m: short_names.get(m, m))


def clean(value, digits=0):
    """Round a number for the website, and turn missing values (NaN) into None (null in JavaScript)."""
    if pd.isna(value):
        return None
    if digits == 0:
        return int(round(value))
    return round(float(value), digits)


# Keep schools that show up in at least one figure (complete institution data, or at least one program)
keep = schools["HAS_CORE"] | schools["unitid"].isin(programs["unitid"])
schools = schools[keep].sort_values("name").reset_index(drop=True)

# A few schools share a name, so add the city and state to those
duplicate = schools["name"].duplicated(keep=False)
schools["label"] = np.where(
    duplicate,
    schools["name"] + " (" + schools["city"] + ", " + schools["state"] + ")",
    schools["name"],
)
label_by_id = dict(zip(schools["unitid"], schools["label"]))
sector_by_id = dict(zip(schools["unitid"], schools["sector"]))

# The school dropdown only lists schools with complete school-level data AND at least one major,
# so every figure has something to show for the selected school
schools["in_picker"] = schools["HAS_CORE"] & schools["unitid"].isin(programs["unitid"])

income_cols = [f"net_price_income_q{q}" for q in range(1, 6)]
school_list = []
for _, row in schools.iterrows():
    school_list.append(
        {
            "name": row["label"],
            "state": row["state"],
            "sector": row["sector"],
            "has_core": bool(row["HAS_CORE"]),
            "in_picker": bool(row["in_picker"]),
            "net_price": clean(row["net_price"]),
            "sticker": clean(row["sticker_cost"]),
            "earnings": clean(row["earn_median_10yr_after_entry"]),
            "sat": clean(row["sat_avg"]),
            "pell": clean(row["pct_pell"], 4),
            "net_by_income": [clean(row[c]) for c in income_cols],
        }
    )

# Programs (one row per school + major)
program_list = []
for _, row in programs.iterrows():
    program_list.append(
        {
            "school": label_by_id[row["unitid"]],
            "sector": sector_by_id[row["unitid"]],
            "major": row["major_short"],
            "earnings": clean(row["earn_median_5yr_after_grad"]),
            "debt": clean(row["debt_median_completers"]),
        }
    )

# Majors: box plot numbers (Figure 4) and median debt ratio (Figure 6)
programs["debt_ratio"] = (
    programs["debt_median_completers"] / programs["earn_median_5yr_after_grad"]
)
major_list = []
for major, group in programs.groupby("major_short"):
    earn = group["earn_median_5yr_after_grad"]
    # some majors have no debt data at all
    ratios = group["debt_ratio"].dropna()
    major_list.append(
        {
            "name": major,
            "n": len(group),
            # Figure 4 shows majors offered at 300+ schools
            "common": len(group) >= 300,
            "national_median": clean(group["earn_national_major_median_5yr"].iloc[0]),
            "p10": clean(earn.quantile(0.10)),
            "q1": clean(earn.quantile(0.25)),
            "median": clean(earn.median()),
            "q3": clean(earn.quantile(0.75)),
            "p90": clean(earn.quantile(0.90)),
            "median_debt_ratio": clean(ratios.median(), 4) if len(ratios) > 0 else None,
        }
    )

# Figure 2: median net price by family income, for each sector
core = schools[schools["HAS_CORE"]]
sector_medians = {}
for sector, group in core.groupby("sector"):
    sector_medians[sector] = [clean(group[c].median()) for c in income_cols]

# Figure 3: correlation and line of best fit for each school characteristic
fits = {}
for key, col in {
    "net_price": "net_price",
    "sticker": "sticker_cost",
    "sat": "sat_avg",
    "pell": "pct_pell",
}.items():
    d = core[[col, "earn_median_10yr_after_entry"]].dropna()
    slope, intercept = np.polyfit(d[col], d["earn_median_10yr_after_entry"], 1)
    # skip the most extreme 0.5% on each end
    x_start, x_end = (
        d[col].quantile(0.005),
        d[col].quantile(0.995),
    )
    fits[key] = {
        "r": round(d[col].corr(d["earn_median_10yr_after_entry"]), 2),
        "n": len(d),
        "line_x": [float(x_start), float(x_end)],
        "line_y": [
            float(intercept + slope * x_start),
            float(intercept + slope * x_end),
        ],
    }

data = {
    "schools": school_list,
    "programs": program_list,
    "majors": major_list,
    "sector_medians": sector_medians,
    "fits": fits,
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(
    "const DATA = " + json.dumps(data, separators=(",", ":")) + ";\n", encoding="utf-8"
)
print(
    f"Wrote {OUT} ({OUT.stat().st_size / 1e6:.1f} MB): "
    f"{len(school_list)} schools, {len(major_list)} majors, {len(program_list)} programs"
)
for key, f in fits.items():
    print(f"  {key}: r = {f['r']} (n = {f['n']})")
