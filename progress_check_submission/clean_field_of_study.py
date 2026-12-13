"""
Clean the College Scorecard field-of-study file and merge school-level context.

Input : Data/raw/Most-Recent-Cohorts-Field-of-Study.csv (or .zip) (College Scorecard, U.S. Dept. of
        Education, "Most Recent Data by Field of Study", collegescorecard.ed.gov/data/)
        Data/cleaned/scorecard_clean.csv  (output of code/clean_scorecard.py -- run that first)
Output: Data/cleaned/field_of_study_clean.csv
"""

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# Raw file: the unzipped CSV from collegescorecard.ed.gov, or a zip containing only that CSV
RAW_CSV = ROOT / "Data" / "raw" / "Most-Recent-Cohorts-Field-of-Study.csv"
RAW_ZIP = ROOT / "Data" / "raw" / "Most-Recent-Cohorts-Field-of-Study.zip"
RAW = RAW_CSV if RAW_CSV.exists() else RAW_ZIP
SCHOOLS = ROOT / "Data" / "cleaned" / "scorecard_clean.csv"
OUT = ROOT / "Data" / "cleaned" / "field_of_study_clean.csv"

KEEP = {
    "UNITID": "unitid",
    "INSTNM": "name",
    "CIPCODE": "cip4",
    "CIPDESC": "major",
    "IPEDSCOUNT2": "graduates_recent_year",
    "EARN_MDN_1YR": "earn_median_1yr_after_grad",
    "EARN_MDN_4YR": "earn_median_4yr_after_grad",
    "EARN_MDN_5YR": "earn_median_5yr_after_grad",
    "EARN_MDN_5YR_NAT": "earn_national_major_median_5yr",
    "DEBT_ALL_STGP_EVAL_MDN": "debt_median_completers",
}

# 2-digit CIP families (NCES Classification of Instructional Programs)
CIP2 = {
    1: "Agriculture",
    28: "Military Science",
    34: "Health-Related Knowledge",
    36: "Leisure & Recreation",
    53: "High School Diplomas",
    3: "Natural Resources",
    4: "Architecture",
    5: "Area & Ethnic Studies",
    9: "Communication",
    10: "Communications Tech",
    11: "Computer Science",
    12: "Personal Services",
    13: "Education",
    14: "Engineering",
    15: "Engineering Tech",
    16: "Foreign Languages",
    19: "Family & Consumer Sci",
    22: "Legal Studies",
    23: "English",
    24: "Liberal Arts",
    25: "Library Science",
    26: "Biology",
    27: "Mathematics & Statistics",
    29: "Military Tech",
    30: "Interdisciplinary",
    31: "Parks & Recreation",
    38: "Philosophy & Religion",
    39: "Theology",
    40: "Physical Sciences",
    41: "Science Tech",
    42: "Psychology",
    43: "Security & Protective Svcs",
    44: "Public Administration",
    45: "Social Sciences",
    46: "Construction Trades",
    47: "Mechanic & Repair",
    48: "Precision Production",
    49: "Transportation",
    50: "Visual & Performing Arts",
    51: "Health Professions",
    52: "Business",
    54: "History",
}

SCHOOL_COLS = [
    "unitid",
    "state",
    "region",
    "sector",
    "admission_rate",
    "selectivity",
    "sat_avg",
    "pct_pell",
    "sticker_cost",
    "net_price",
    "net_price_quintile",
    "earn_median_10yr_after_entry",
    "HAS_CORE",
]


def main():
    d = pd.read_csv(
        RAW, low_memory=False, na_values=["PrivacySuppressed", "NULL", "PS"]
    )
    d = d[(d["CREDLEV"] == 3) & d["EARN_MDN_5YR"].notna()]
    out = d[list(KEEP)].rename(columns=KEEP)
    out["cip2"] = out["cip4"] // 100
    out.insert(out.columns.get_loc("major") + 1, "major_family", out["cip2"].map(CIP2))
    out["major"] = out["major"].str.rstrip(".")

    # Earnings relative to the national median for the same major
    out["earn_vs_national_major"] = (
        out["earn_median_5yr_after_grad"] / out["earn_national_major_median_5yr"]
    )

    schools = pd.read_csv(SCHOOLS, usecols=SCHOOL_COLS).rename(
        columns={"earn_median_10yr_after_entry": "school_earn_median_10yr"}
    )
    # bachelor's-granting schools only
    out = out.merge(schools, on="unitid", how="inner")

    out.to_csv(OUT, index=False)
    print(
        f"Wrote {OUT.name}: {len(out)} programs at {out['unitid'].nunique()} schools, "
        f"{out['major'].nunique()} majors x {out.shape[1]} columns"
    )


if __name__ == "__main__":
    main()
