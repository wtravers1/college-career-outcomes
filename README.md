# Does an Expensive College Pay Off?
**DATA 303 Data Visualization, Final Project** · Gavin N, Wyatt T, Harrison G · Last updated December 14, 2026

**Research question:** Does attending a more expensive college lead to better career outcomes, or do
expensive schools mostly enroll students who would earn more anyway? And how much does your *major*
matter compared with your *school*?

---

## 1. What we landed on

Three final figures (static versions in `figures/`, code in `final_visuals.ipynb`), each a different chart type,
each highlighting one example school and major (currently **William & Mary, Economics**) to show "where you land."

| # | Chart type | Dataset | What it shows |
|---|---|---|---|
| 1 | Scatter plot | Institution file | Net price vs. median earnings 10 years after enrolling for 1,591 four-year colleges, colored by sector (public / private nonprofit / for-profit). W&M marked with a star; MIT, Harvard, UVA labeled for reference. |
| 2 | Box plot | Field-of-study file | Earnings 5 years after graduating for the 24 most common majors. Each box = middle 50% of schools offering that major, whiskers = 10th–90th percentile. Economics highlighted; W&M's value marked. |
| 3 | Histogram | Field-of-study file | Economics earnings at all 360 schools reporting it. Blue = schools whose graduates earn less than W&M's; lines for W&M and the national median. |

**Final format: website (`site/`).** The reader picks a school and major once (sticky bar at the top) and all six
figures update to highlight where they land. Every figure is interactive (hover details, zoom), well above the
"at least half" requirement. Open `site/index.html` in any browser; it works offline (Plotly is bundled in `site/js/`).

Website figure order (numbers on the site differ from the notebook):

| Site # | Chart type | Dataset | What it shows | Notebook # |
|---|---|---|---|---|
| 1 | Scatter plot | Institution | Net price vs. 10-yr earnings, colored by sector, your school starred | 1 |
| 2 | Line/dot chart | Institution | Your school's net price at each family-income bracket vs. the median school in its sector, with sticker price | new |
| 3 | Small multiples (4 scatters, shared y) | Institution | Net price (r=0.30), sticker (0.51), SAT (0.72), Pell share (−0.51) vs. earnings | new |
| 4 | Box plot | Field of study | Earnings by major (24 common majors + yours), your school starred | 2 |
| 5 | Histogram | Field of study | Your major's earnings across schools, split at your school | 3 |
| 6 | Scatter plot | Field of study | Debt at graduation vs. 5-yr earnings for your major, colored by sector | new |

To rebuild the site data after changing the cleaned CSVs: `python code/build_site_data.py` (writes `site/data/site_data.js`).
Site code: `site/index.html` (text and layout), `site/css/style.css`, `site/js/app.js` (all six figures and the picker).
Orange italic `[Write-up: ...]` lines in `index.html` (class `todo`) mark where the written narrative goes.

## 2. Key findings (the story)

1. **Price looks like it matters, but only loosely.** Net price and earnings correlate at only **r = 0.30** (Figure 1).
   Median earnings rise from about $53k at the cheapest fifth of schools to about $70k at the most expensive fifth.
2. **The sticker price is misleading.** Sticker price correlates with earnings at 0.51, net price at only 0.30.
   Harvard's sticker price is $89k but its net price is $19k, about the same as W&M's ($18.9k).
3. **Who gets in matters more than what you pay.** Incoming SAT scores correlate with earnings at 0.72; the
   share of low-income (Pell) students at −0.51. Schools admitting under 25% have median earnings of ~$92k vs. ~$60k
   elsewhere, for only ~$3–5k more in net price. Within the most selective schools, paying more is not tied to higher earnings at all.
4. **Major beats school.** Across all 25,523 programs, major alone explains ~60% of the variation in (log) earnings,
   school alone ~36%, both together ~83% (Figure 2).
5. **But school matters more for some majors than others.** Mechanical engineering and nursing are tight (school
   barely matters); computer science, finance and economics are spread wide. Paying for the most expensive fifth of
   schools goes with +37–41% earnings in CS/accounting but only +3–10% in fine arts, teaching and nursing.
6. **Debt:** median debt-to-earnings is 0.33 at public schools, 0.39 at private nonprofits, 0.57 at for-profits.
7. **Example (W&M Economics):** $110,622 five years out, 23% above the national median ($89,628), higher than
   83% of the other 359 schools reporting economics (Figure 3).

## 3. How we got here (decision log)

**Choosing the topic.** Our proposal had two ideas: (1) high school football participation trends and (2) whether
expensive colleges lead to better outcomes. We chose #2 because it has one strong, free, official data source.

**Finding the data.** The proposal listed College Scorecard, IPEDS and BLS. We found that the College Scorecard
(U.S. Dept. of Education) already includes the IPEDS cost/admissions/graduation data plus IRS-based earnings and
federal loan debt, so one source covers everything. Other sources we considered:
- *Georgetown CEW college ROI rankings*: useful benchmark, but full data requires emailing them. Not used.
- *Opportunity Insights Mobility Report Cards* (Chetty et al.): parent income vs. student outcomes by college;
  would address selection bias but uses older cohorts (born 1980–91). Kept as background reading only.
- *BLS*: only needed if we inflation-adjust; not used.
- Chetty, Deming & Friedman (2023) is useful background for the conclusion: Ivy-Plus colleges raise the chance of
  reaching the top 1% but have much smaller effects on average earnings.

**Adding a second dataset.** The course does not require a set number of datasets. We added the Scorecard
*field-of-study* file (same source, same school ID) because school-level earnings hide what students majored in.
That became the "is it the school or the major?" part of the story.

**Cleaning.** The institution file has 3,379 columns, mostly the same measure split by subgroup. We cut it to 38
columns with readable names and the field-of-study file from 230 to 25. Both were verified (no duplicate schools or
programs, every program matches a school, rates between 0 and 1, net price never above sticker price; unusual values
such as CUNY's ~$1k net prices checked and confirmed real).

**Iterating on visuals.**
1. First drafts (6 figures): price vs. earnings scatter, sticker vs. net price dumbbell, scatter split by selectivity,
   debt-to-earnings by sector, earnings spread by major, and a school/major lookup tool.
2. We liked the price scatter and the major-spread chart best. The major chart (cheapest vs. most expensive fifth,
   "premium" percentages) was too complicated, and the lookup tool had too much going on.
3. Idea we landed on: three figures, one school/major input, every figure highlights where you land.
4. The bar-chart version of the major figure looked off (a bar with a range line, and the school marker sitting outside
   the range), so we switched to a **box plot**, which shows the spread across schools directly.
5. Restyled all three in matplotlib to match our class notebooks (class color palette, Title Case titles, (n=…) labels,
   gray explanation box, custom legends) so they read like our coursework.

## 4. Data

**Source:** U.S. Department of Education, College Scorecard, https://collegescorecard.ed.gov/data/ (data updated June 10, 2026).

| File | Rows × columns | Notes |
|---|---|---|
| `Data/raw/Most-Recent-Cohorts-Institution.zip` | 6,272 schools × 3,379 | "Most Recent Institution-Level Data" (zipped CSV, 102 MB unzipped) |
| `Data/raw/Most-Recent-Cohorts-Field-of-Study.zip` | 223,587 programs × 230 | "Most Recent Data by Field of Study" (zipped CSV, 198 MB unzipped) |
| `Data/cleaned/scorecard_clean.csv` | 1,935 schools × 38 | Operating, mainly bachelor's-granting schools. `HAS_CORE == True` → 1,591 with net price, earnings, debt and grad rate |
| `Data/cleaned/field_of_study_clean.csv` | 25,523 programs × 25 | Bachelor's programs with 5-yr earnings, 306 majors, 1,680 schools; school columns merged in |

**Cleaning decisions**
- Schools: `PREDDEG == 3` (mainly bachelor's) and `CURROPER == 1` (currently operating).
- "PrivacySuppressed", "PS", "NULL" → missing. Carnegie code −2 ("not applicable") → missing.
- Net price combines the separate public/private columns (`NPT4_PUB` / `NPT4_PRIV`), also by family income quintile.
- Derived: `debt_to_earnings`, `net_price_quintile`, `selectivity` band (admit <25%, 25–50%, 50–75%, 75–100%).
- Programs: bachelor's only (`CREDLEV == 3`) with reported 5-year earnings; joined to schools on `unitid`.

**Key columns:** `net_price`, `sticker_cost`, `earn_median_10yr_after_entry`, `debt_median_completers`,
`admission_rate`, `sector`, `pct_pell`, `grad_rate_6yr` (schools); `major`, `earn_median_5yr_after_grad`,
`earn_national_major_median_5yr` (programs).

## 5. Folder structure and how to run

```
FinalProject/
├── README.md                  this file
├── final_visuals.ipynb        builds the three final figures
├── figures/                   fig1_price_vs_earnings.png, fig2_earnings_by_major.png, fig3_major_distribution.png
├── Data/
│   ├── raw/                   original Scorecard downloads (zipped)
│   └── cleaned/               cleaned CSVs used by the notebook
├── code/
│   ├── clean_scorecard.py     raw institution file → Data/cleaned/scorecard_clean.csv
│   └── clean_field_of_study.py raw field-of-study file → Data/cleaned/field_of_study_clean.csv
├── docs/                      assignment instructions, rubric, proposal, example projects
└── _archive/                  earlier drafts and the interactive prototype (not needed to run anything)
```

**To reproduce:** `pip install pandas numpy matplotlib seaborn`, then from the `FinalProject` folder:
1. `python code/clean_scorecard.py`
2. `python code/clean_field_of_study.py` (needs step 1's output)
3. Run all cells in `final_visuals.ipynb`

The cleaned CSVs are already included, so you can skip straight to step 3. To highlight a different school or major,
change `example_school` / `example_major` in the notebook's fourth cell.

## 6. Limitations to mention in the write-up
- Earnings and debt cover only students who received federal financial aid.
- Correlation, not causation: selective and expensive schools enroll better-prepared, wealthier students.
- Institution earnings are measured from *entry* (includes students who didn't finish); program earnings are
  *graduates only*, 5 years after graduating.
- Small programs are suppressed for privacy, so Figures 2–3 mostly reflect popular majors at larger schools.
- The for-profit group is small (81 schools with complete data) and chains repeat values across campuses.

## 7. Next steps
- [ ] Write the narrative (question → Figure 1 → Figure 2 → Figure 3 → conclusion and limitations).
- [x] Build the website: one school/major input that updates all six figures (`site/`).
- [ ] Paste the narrative into the orange `[Write-up: ...]` lines in `site/index.html`, then host `site/` on GitHub Pages like the example projects in `docs/`.
- [ ] Progress report: one-page write-up + PDF of the three figures (in `figures/`).
- [ ] Reference list with consistent formatting; say which figure uses which dataset.

## 8. References
- U.S. Department of Education. *College Scorecard data* (institution-level and field-of-study files, updated June 10, 2026). https://collegescorecard.ed.gov/data/
- Chetty, R., Deming, D. J., & Friedman, J. N. (2023). *Diversifying Society's Leaders? The Determinants and Causal Effects of Admission to Highly Selective Private Colleges.* NBER Working Paper 31492.
- Chetty, R., Friedman, J. N., Saez, E., Turner, N., & Yagan, D. (2017). *Mobility Report Cards: The Role of Colleges in Intergenerational Mobility.* NBER Working Paper 23618. Data: https://opportunityinsights.org/data/
- Georgetown University Center on Education and the Workforce. *Ranking 4,600 Colleges by ROI* (2025) and *Buyer Beware* (college major ROI). https://cew.georgetown.edu
