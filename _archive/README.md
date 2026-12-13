# DATA 303 Final Project — Does an expensive college pay off?

Group: Gavin N, Wyatt T, Harrison G

**Question:** Does attending a more expensive college lead to better career outcomes — or do
expensive schools just enroll students who would succeed anyway, and does your major matter more?

## Folder contents

| Path | What it is |
|---|---|
| `Data/scorecard_clean.csv` | One row per school: 1,935 currently operating, mainly bachelor's-granting colleges, 38 columns. Filter `HAS_CORE == True` for the 1,591 schools with net price, earnings, debt and grad rate all present. |
| `Data/field_of_study_clean.csv` | One row per bachelor's program (school × major): 25,523 programs, 306 majors, 1,680 schools, 25 columns. School-level columns (net price, sector, selectivity) are already merged in. |
| `code/clean_scorecard.py` | Builds `scorecard_clean.csv` from the raw institution file. |
| `code/clean_field_of_study.py` | Builds `field_of_study_clean.csv` from the raw field-of-study file (run after the script above). |
| `code/make_figures.py` | Builds Figures 1–5 (`figures/*.html` interactive + `*.png` static). |
| `code/make_explorer.py` + `code/explorer_template.html` | Builds Figure 6, the "find your school and major" explorer. |
| `figures/` | Draft figures. Open the `.html` files in a browser to use the interactive versions. |

## Reproducing from scratch

1. Download from https://collegescorecard.ed.gov/data/ (June 10, 2026 release):
   - "Most Recent Institution-Level Data" → `Data/Most-Recent-Cohorts-Institution.csv`
   - "Most Recent Data by Field of Study" → `Data/Most-Recent-Cohorts-Field-of-Study.csv`
   (Not included in this zip: ~300 MB combined.)
2. `pip install pandas numpy plotly kaleido` (for PNG export also run `plotly_get_chrome` once)
3. From the `FinalProject` folder run, in order:
   ```
   python code/clean_scorecard.py
   python code/clean_field_of_study.py
   python code/make_figures.py
   python code/make_explorer.py
   ```
The cleaned CSVs are already included, so you can skip steps 1 and the first two scripts.

## Key columns

**scorecard_clean.csv**
- `net_price` — average annual cost after grants for aid recipients (public + private columns combined); `net_price_income_q1`–`q5` by family income ($0–30k … $110k+)
- `sticker_cost` — published cost of attendance (in-state for public schools)
- `earn_median_10yr_after_entry` — main earnings measure (federal aid recipients, 10 years after starting college); also 6-year and 4-years-after-graduation versions
- `debt_median_completers`, `debt_to_earnings` (= debt ÷ 10-yr earnings)
- `admission_rate`, `selectivity` (<25%, 25–50%, 50–75%, 75–100%), `sat_avg` (missing for ~half), `pct_pell` (low-income share), `grad_rate_6yr`
- `sector` (Public / Private nonprofit / Private for-profit), `net_price_quintile` (Lowest … Highest)

**field_of_study_clean.csv**
- `major` (4-digit CIP name), `major_family` (2-digit CIP group)
- `earn_median_5yr_after_grad` — main measure (graduates only); also 1-yr and 4-yr versions
- `earn_national_major_median_5yr`, `earn_vs_national_major` (1.0 = national median for that major)
- `debt_median_completers`, plus the school-level columns above

## Cleaning decisions
- Kept schools with `PREDDEG == 3` (mainly bachelor's) and `CURROPER == 1` (currently operating).
- "PrivacySuppressed", "PS" and "NULL" → missing. Carnegie code −2 ("not applicable") → missing.
- Programs: bachelor's only (`CREDLEV == 3`) with reported 5-year earnings; small programs are suppressed by ED.

## Limitations to mention in the write-up
- Earnings and debt cover only students who received federal financial aid.
- Correlation, not causation: expensive/selective schools enroll better-prepared, wealthier students.
- Institution earnings are measured from entry (includes non-completers); program earnings are graduates only.
- For-profit group is small (90 schools with complete data) and chains repeat values across campuses.

Source: U.S. Department of Education, College Scorecard, https://collegescorecard.ed.gov/data/ (data updated June 10, 2026).
