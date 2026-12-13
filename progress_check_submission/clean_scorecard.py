"""
Clean the College Scorecard institution file for the DATA 303 final project.

Input : Data/raw/Most-Recent-Cohorts-Institution.csv (or .zip) (College Scorecard, U.S. Dept. of
        Education, "Most Recent Institution-Level Data", collegescorecard.ed.gov/data/)
Output: Data/cleaned/scorecard_clean.csv
"""

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# Raw file: the unzipped CSV from collegescorecard.ed.gov, or a zip containing only that CSV
RAW_CSV = ROOT / "Data" / "raw" / "Most-Recent-Cohorts-Institution.csv"
RAW_ZIP = ROOT / "Data" / "raw" / "Most-Recent-Cohorts-Institution.zip"
RAW = RAW_CSV if RAW_CSV.exists() else RAW_ZIP
OUT = ROOT / "Data" / "cleaned" / "scorecard_clean.csv"

# Change scorecard column to readable name
KEEP = {
    # identity / context
    "UNITID": "unitid",
    "INSTNM": "name",
    "CITY": "city",
    "STABBR": "state",
    "REGION": "region_code",
    "CONTROL": "control_code",
    "CCBASIC": "carnegie_code",
    "LOCALE": "locale_code",
    "UGDS": "undergrad_enrollment",
    # selectivity / who enrolls
    "ADM_RATE": "admission_rate",
    "SAT_AVG": "sat_avg",
    "PCTPELL": "pct_pell",
    "PCTFLOAN": "pct_federal_loan",
    "FIRST_GEN": "pct_first_gen",
    # cost
    "COSTT4_A": "sticker_cost",
    "TUITIONFEE_IN": "tuition_in_state",
    "TUITIONFEE_OUT": "tuition_out_state",
    # outcomes
    "C150_4": "grad_rate_6yr",
    "RET_FT4": "retention_rate",
    "MD_EARN_WNE_P6": "earn_median_6yr_after_entry",
    "MD_EARN_WNE_P10": "earn_median_10yr_after_entry",
    "PCT25_EARN_WNE_P10": "earn_p25_10yr",
    "PCT75_EARN_WNE_P10": "earn_p75_10yr",
    "MD_EARN_WNE_4YR": "earn_median_4yr_after_grad",
    "GRAD_DEBT_MDN": "debt_median_completers",
    "GRAD_DEBT_MDN10YR": "debt_monthly_payment_10yr",
}

CONTROL = {1: "Public", 2: "Private nonprofit", 3: "Private for-profit"}
REGION = {
    0: "U.S. Service Schools",
    1: "New England",
    2: "Mid East",
    3: "Great Lakes",
    4: "Plains",
    5: "Southeast",
    6: "Southwest",
    7: "Rocky Mountains",
    8: "Far West",
    9: "Outlying Areas",
}


def main():
    df = pd.read_csv(
        RAW, low_memory=False, na_values=["PrivacySuppressed", "NULL", "PS"]
    )
    df = df[(df["PREDDEG"] == 3) & (df["CURROPER"] == 1)].copy()

    # Net price is reported in separate public / private columns; combine them.
    df["net_price"] = df["NPT4_PUB"].fillna(df["NPT4_PRIV"])
    # net price by family income bracket (1 = $0-30k ... 5 = $110k+)
    for q in range(1, 6):
        df[f"net_price_income_q{q}"] = df[f"NPT4{q}_PUB"].fillna(df[f"NPT4{q}_PRIV"])

    out = df[
        list(KEEP) + ["net_price"] + [f"net_price_income_q{q}" for q in range(1, 6)]
    ]
    out = out.rename(columns=KEEP)
    # -2 = "not applicable"
    out["carnegie_code"] = out["carnegie_code"].where(out["carnegie_code"] >= 0)
    out.insert(
        out.columns.get_loc("control_code") + 1,
        "sector",
        out["control_code"].map(CONTROL),
    )
    out.insert(
        out.columns.get_loc("region_code") + 1, "region", out["region_code"].map(REGION)
    )

    # Derived measures
    out["debt_to_earnings"] = (
        out["debt_median_completers"] / out["earn_median_10yr_after_entry"]
    )
    out["net_price_quintile"] = pd.qcut(
        out["net_price"], 5, labels=["Lowest", "Low", "Middle", "High", "Highest"]
    )
    out["selectivity"] = pd.cut(
        out["admission_rate"],
        [0, 0.25, 0.50, 0.75, 1.0],
        labels=["<25%", "25-50%", "50-75%", "75-100%"],
        include_lowest=True,
    )
    out["HAS_CORE"] = (
        out[
            [
                "net_price",
                "earn_median_10yr_after_entry",
                "debt_median_completers",
                "grad_rate_6yr",
            ]
        ]
        .notna()
        .all(axis=1)
    )

    out.to_csv(OUT, index=False)
    print(
        f"Wrote {OUT.name}: {len(out)} schools x {out.shape[1]} columns "
        f"({out['HAS_CORE'].sum()} with complete core data)"
    )


if __name__ == "__main__":
    main()
