# Does an Expensive College Pay Off?
**DATA 303 Data Visualization, Final Project** · Gavin N, Wyatt T, and Harrison G · Fall 2026

**Website:** https://wtravers1.github.io/college-career-outcomes/

**Research question:** Does attending a more expensive college lead to better career outcomes, and how much does
your *major* matter compared with your *school*?

The website has the full written narrative and six interactive figures. A school and major picker at the top
(state, school, major) updates every figure, and all figures have hover details and zoom.

| # | Chart type | Dataset | What it shows |
|---|---|---|---|
| 1 | Scatter plot | Institution | Net price vs. median earnings 10 years after enrolling, colored by sector |
| 2 | Line chart | Institution | Net price at each family income bracket for the selected school vs. the median school in its sector |
| 3 | Small multiples (4 scatter plots) | Institution | Net price, sticker price, SAT score, and Pell share vs. earnings |
| 4 | Box plot | Field of study | Earnings 5 years after graduating for the 24 most common majors |
| 5 | Histogram | Field of study | Earnings for the selected major across every school that reports it |
| 6 | Scatter plot | Field of study | Federal loan debt at graduation vs. earnings for the selected major |

## Data
U.S. Department of Education, College Scorecard (data updated June 10, 2026): https://collegescorecard.ed.gov/data/

| File | Rows × columns | Notes |
|---|---|---|
| `Data/raw/Most-Recent-Cohorts-Institution.zip` | 6,272 schools × 3,379 | "Most Recent Institution-Level Data" |
| `Data/raw/Most-Recent-Cohorts-Field-of-Study.zip` | 223,587 programs × 230 | "Most Recent Data by Field of Study" |
| `Data/cleaned/scorecard_clean.csv` | 1,935 schools × 38 | Operating, mainly bachelor's-granting schools (1,591 with complete price, earnings, and debt data) |
| `Data/cleaned/field_of_study_clean.csv` | 25,523 programs × 25 | Bachelor's programs with 5-year earnings, 306 majors, joined to schools on `unitid` |

The data files are not in this repository because of their size (see `.gitignore`). To get the raw data:
1. Go to https://collegescorecard.ed.gov/data/
2. Download "Most Recent Institution-Level Data" and "Most Recent Data by Field of Study".
3. Put both zip files in `Data/raw/`. The cleaning scripts read them straight from the zips (unzip them first if needed
   and name the CSVs `Most-Recent-Cohorts-Institution.csv` and `Most-Recent-Cohorts-Field-of-Study.csv`).

**Cleaning decisions:** kept schools with `PREDDEG == 3` (mainly bachelor's) and `CURROPER == 1` (currently operating);
"PrivacySuppressed", "PS", and "NULL" set to missing; net price combines the public/private columns (also by family income
bracket); bachelor's programs only (`CREDLEV == 3`) with reported 5-year earnings.

## Folder structure
```
FinalProject/
├── README.md
├── index.html                  redirects the GitHub Pages link to site/
├── site/                       the website
│   ├── index.html              text and layout
│   ├── css/style.css
│   ├── js/app.js               all six figures and the school/major picker
│   ├── js/plotly.min.js        Plotly.js library (bundled so the site works offline)
│   └── data/site_data.js       data for the site, made by code/build_site_data.py
├── code/
│   ├── clean_scorecard.py      raw institution file -> Data/cleaned/scorecard_clean.csv
│   ├── clean_field_of_study.py raw field-of-study file -> Data/cleaned/field_of_study_clean.csv
│   └── build_site_data.py      cleaned CSVs -> site/data/site_data.js
├── final_visuals.ipynb         static matplotlib versions of Figures 1, 4 and 5
├── figures/                    PNGs saved by the notebook
└── Data/                       raw/ and cleaned/ (not on GitHub)
```

## How to run
Requirements: Python 3 with pandas, numpy, matplotlib (3.10+), and seaborn (`pip install pandas numpy matplotlib seaborn`).
From the `FinalProject` folder:
1. `python code/clean_scorecard.py`
2. `python code/clean_field_of_study.py` (needs step 1's output)
3. `python code/build_site_data.py` (rebuilds the website data)
4. Open `site/index.html` in a browser. No server needed.
5. Optional: run all cells in `final_visuals.ipynb` for the static figures.

## References
- U.S. Department of Education. *College Scorecard data: Most Recent Institution-Level Data and Most Recent Data by Field of Study* (updated June 10, 2026). https://collegescorecard.ed.gov/data/ (Figures 1–3 use the institution-level data; Figures 4–6 use the field-of-study data).
- Chetty, R., Deming, D. J., & Friedman, J. N. (2023). *Diversifying Society's Leaders? The Determinants and Causal Effects of Admission to Highly Selective Private Colleges.* NBER Working Paper 31492.
- Plotly Technologies Inc. *Plotly.js*. https://plotly.com/javascript/ (interactive visualization library).
