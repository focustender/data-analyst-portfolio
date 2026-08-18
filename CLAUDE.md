# Data Analyst Portfolio - Healthcare/Telehealth

## Goal
Build 3 interview-ready data analyst portfolio projects, healthcare/telehealth themed,
sourced from Kaggle and official government data. Timeline: ~1 week. Purpose: support
a move into analytics (currently do freelance design work + work at a coffee shop,
networking toward analytics roles). Should be able to confidently explain the build
and choices in an interview.

## Skills being built
SQL, Python, Tableau Public (originally planned Power BI, switched because Power BI
Desktop isn't available on Mac, Tableau Public is Mac-native and free).

## Folder structure
```
~/Documents/portfolio/
├── 01-sql-hospital-readmissions/data/
├── 02-python-telehealth-noshow/data/
├── 03-tableau-healthcare-dashboard/data/
├── 04-drug-access-forecasting/data/
└── 05-facilities-maintenance-analytics/data/
```
This folder is its own git repo (`git init` run 2026-08-17 directly inside
`~/Documents/portfolio`), separate from an unrelated repo that turned out to be
rooted at the home directory. No GitHub remote set yet.

## Project 1 - SQL: Hospital Readmissions & Utilization Risk
- Dataset: Kaggle "Hospital Readmissions" (dubradave/hospital-readmissions), a
  simplified single-table cut of the Diabetes 130-US Hospitals data.
- Tool: DB Browser for SQLite.
- Built: split into `encounters`/`diagnoses`/`lab_tests` tables, analyzed readmission
  risk by age, prior inpatient/ER utilization, and estimated outreach value. Full
  writeup in `01-sql-hospital-readmissions/README.md`.
- Status: **complete.**

## Project 2 - Python: Telehealth-Style No-Show Prediction
- Dataset: Kaggle "Medical Appointment No Shows" (joniarroba/noshowappointments),
  110,521 Brazilian clinic appointments with scheduling lead time, SMS reminders,
  chronic condition flags, a `scholarship` (low-income welfare) flag, and no-show
  outcome.
- Tool: conda env named `portfolio` (Python 3.11, pandas, numpy, scikit-learn,
  matplotlib, seaborn, jupyterlab, sqlalchemy).
- Built: EDA centered on whether the SMS reminder system serves low-income patients
  as well as everyone else, engineered lead-time/age buckets, compared logistic
  regression vs. random forest, tested a scholarship x SMS interaction term to
  formally check the accessibility finding. Full writeup in
  `02-python-telehealth-noshow/README.md`.
- Status: **complete.**

## Project 3 - Tableau: Hospital Cost & Rurality Dashboard
- Dataset switched (2026-08-17) from the original Kaggle "Healthcare Dataset"
  (prasad22/healthcare-dataset) after profiling showed its billing/length-of-stay
  fields were essentially random noise, uncorrelated with condition, insurance
  provider, or admission type. That file is still in `data/healthcare_dataset.csv`
  but unused.
- New dataset: **CMS Medicare Inpatient Hospitals by Provider and Service**
  (data.cms.gov), official federal data, 2019-2023, ~790K combined rows covering
  2,945 hospitals, 534 diagnosis groups (DRGs), all 50 states, and a real
  Rural-Urban Commuting Area (RUCA) rurality classification per hospital.
- Tool: Tableau Public. Note: Tableau Public saves workbooks publicly by default,
  fine here since this is de-identified, aggregate, publicly released government
  data, not patient-level.
- Plan: exec-style dashboard built around cost by diagnosis (real signal: $13K to
  $2M average charge depending on DRG severity) and cost by rurality (real signal:
  metro-core hospitals average ~$96K/admission vs. ~$50K in rural areas), plus a
  multi-year volume trend (national Medicare inpatient discharges dropped from
  6.96M in 2019 to 5.61M in 2020 and haven't recovered to pre-pandemic levels by
  2023). Trade-off from the dataset switch: no multi-payer comparison (Medicare
  fee-for-service only) and no length-of-stay field (hospital/DRG-level aggregates,
  not patient encounters), so those pieces of the original plan were dropped.
- Data prep: `03-tableau-healthcare-dashboard/load_data.py` combines the 5 yearly
  CSVs, adds a `Year` column, and derives `avg_non_medicare_payment` (total payment
  minus Medicare's share, i.e. patient cost-sharing plus any third-party payment,
  per the CMS data dictionary) and `is_rural`. The combined output file (~224MB)
  is gitignored since it's over GitHub's 100MB file limit; the 5 yearly source
  files (~40MB each) are committed and `load_data.py` regenerates the combined
  file locally.
- Dashboard built in Tableau: 4 KPI tiles, cost-by-DRG chart, cost-by-rurality
  chart (switched from the full 15-category RUCA breakdown to a simple
  metro/rural split after finding several RUCA categories had fewer than 10
  hospitals backing them, one had just 1 hospital), multi-year volume trend,
  state/year filters applied across all panels.
- Not published to a live Tableau Public link: hit a reproducible app bug where
  the "not an extract yet" error dialog couldn't be dismissed without closing
  the whole workbook, across a full restart. Workbook saved locally instead
  (`HospitalCost_Rurality20192023.twbx`, small enough at ~38MB to commit
  directly) plus an exported dashboard image, both referenced in the README.
- Status: **complete.** Full writeup in `03-tableau-healthcare-dashboard/README.md`.

## Project 4 - BigQuery + Python + Tableau: Drug Access & Affordability Forecasting (Phase 2 flagship)
Started 2026-08-18. Unlike Projects 1-3 (one tool each), this is a single deep
project spanning all three skills, deliberately chosen after phase 1 felt like
breadth over depth. Reach goal: land a data analyst role at a privatized
telehealth company (e.g. Hims & Hers). Job postings pulled from Hims & Hers and
Nordstrom both listed BigQuery + Python pipelines + forecasting as real
requirements, which shaped this project's stack and technique.

- **Question:** how does prescription drug cost and demand vary and trend
  across Hims & Hers' core service lines (weight loss/GLP-1s, hair loss,
  sexual health, mental health)? North star metric is **spend per
  prescription** (chosen deliberately to tie into the accessibility thesis
  running through Projects 2 and 3: rising or high cost-per-script is a
  direct access barrier, not just a finance metric). Secondary metrics:
  prescription volume and category growth rate.
- **Data:** Medicaid State Drug Utilization Data (SDUD), data.medicaid.gov,
  2019-2024, quarterly granularity (24 quarters), filtered from the full
  national dataset (each year is ~500MB / ~5M rows covering every drug in
  every state) down to just the ~15 target drugs via
  `04-drug-access-forecasting/fetch_sdud.py`. Also pulled CMS's annual
  Medicare Part D Spending by Drug file (2020-2024, one row per drug with
  wide year columns) as a secondary source, though its 5 annual points per
  drug are too few for real forecasting on their own, SDUD's 24 quarters is
  the primary forecasting backbone.
- **Stack:** BigQuery (new for phase 2, `gcloud`/`bq` CLI installed via
  Homebrew, project `portfolio-drug-access`, running in free Sandbox mode
  with billing disabled so there's zero cost risk) for data loading/shaping,
  Python for a properly time-based forecasting model (train/test split
  respecting time order, real accuracy metrics like MAPE, not just a fitted
  trend line), Tableau for the exec-facing north star metric dashboard.
- **Deliverable requirement:** must include concrete business recommendations,
  not just technical findings, e.g. flagging a category with rising
  cost-per-script alongside plateauing demand growth as an emerging access
  barrier worth a specific business response.
- **Honest framing:** this is market-wide Medicaid data, a legitimate proxy
  for industry-level demand/cost trends in these drug categories, not Hims &
  Hers' own internal numbers (which aren't public). State this plainly.
- **Findings:** 3 of 4 categories got cheaper or held flat 2019-2024
  (sexual_health -67%, hair_loss +16%, mental_health +18%); weight_loss got
  39% more expensive despite ~5x demand growth, no generic GLP-1s exist yet
  to bring the price down the way generic competition did for the others.
- **Forecasting:** trend/seasonality diagnosed per category before picking
  a method (Holt linear trend for weight_loss/sexual_health, Holt-Winters
  for hair_loss/mental_health, which have real seasonality). Time-based
  train/test split, MAPE 2.8-11.0% across categories. Forward forecast to
  all of 2025 with simulation-based uncertainty bands; caught and fixed a
  bug where additive error produced impossible negative cost bounds, fixed
  with multiplicative error instead.
- **Published live**, unlike Project 3: `Save to Tableau Public` worked
  cleanly this time since the whole workbook was built in the correct
  Tableau Public Desktop app from the start. Live at
  public.tableau.com/app/profile/ian.castorillo/viz/prescriptionDrugAcessAndAffordability/DrugAccessAffordability
- Status: **complete.** Full writeup in `04-drug-access-forecasting/README.md`.

## Project 5 - Python + Tableau: Facilities Maintenance Analytics (Reactive vs. Proactive)
Started 2026-08-18, right after Project 4 and the GitHub remote setup. Different origin
from every other project: built from the user's own real work data (a real employer's
facilities-maintenance export), not Kaggle or government data.

- **Data handling:** the raw file contained real personnel names, building numbers, and
  company identity, a different risk profile than every prior project. Gitignored
  immediately on discovery, confirmed nothing had ever been committed. Rather than just
  anonymizing personnel names as originally requested, flagged the broader risk (company
  name, building numbers, right to publish this data at all) directly and let the user
  choose the path. Chosen path: rebuild the dataset as **fully synthetic**, statistically
  shaped to match real patterns with zero real identifiers, rather than anonymizing the
  real export. Company/building framing: fully generic, no real or invented company name
  anywhere in the project.
- **Architecture:** the real file was read locally, one time, only to extract abstract
  statistical parameters (per-building volume/late-rate arrays, technician workload
  proportions, task-duration distribution shape, monthly volume shape), hardcoded as
  plain unlabeled number arrays into `05-facilities-maintenance-analytics/
  generate_synthetic_data.py`, which is fully committed and has zero dependency on the
  real file.
- **Built:** 639 synthetic preventive-maintenance work orders, Jan-June, 22 buildings, 9
  technicians. EDA found building volume and reliability are decoupled (busiest buildings
  well-managed at 18-20% late, several low-volume buildings run 42-85% late), an
  8-building priority watch list identified from a real gap in the data, Mechanical/
  Utility Systems work overrepresented on the watch list by 11-13pp, and a technician
  workload concentration (4 of 9 technicians carry ~2x the workload of the other 5,
  confirmed in both task count and actual minutes worked, not a counting artifact, though
  late rate itself doesn't vary by technician). Explicitly ruled out a technician-
  building "ownership" pattern as a real finding after determining it was an artifact of
  how the synthetic generator assigns technicians (independent of building), not a
  discovered fact, an example of stating a limitation directly rather than overselling a
  result. Caught and fixed a units bug (task duration was mislabeled `work_hours`,
  corrected to `work_minutes` after the numbers didn't hold up physically as hours, e.g.
  one technician would have logged ~170 "hours" a week).
- **Dashboard:** two Tableau tabs (Reliability Overview: KPIs, volume-vs-reliability
  scatter, priority watch list, maintenance-type breakdown; Staffing & Trends: workload-
  concentration KPI, technician workload chart, monthly trend with dual-axis volume/late
  rate). Hit and fixed several real Tableau bugs along the way: repeated-value SUM
  aggregation inflating KPIs/legends (same root cause recurring across Building Volume,
  Late Rate, and workload fields, fixed each time by switching to AVG/MIN or converting
  to Dimension), an unscoped filter action leaking a second field into cross-chart
  filtering, and an LOD calculation requiring explicit aggregation wrapping when
  referenced inside another calculated field.
- **Published live**: public.tableau.com/app/profile/ian.castorillo/viz/
  FacilityMaintenanceBuildingandTechnicianAnalysis/ReliabilityOverview
- Status: **complete.** Full writeup in `05-facilities-maintenance-analytics/README.md`.

## Status so far
- [x] conda env `portfolio` created and activated, libraries installed
- [x] DB Browser for SQLite installed
- [x] Tableau Public installed
- [x] `gcloud`/`bq` CLI installed, GCP project `portfolio-drug-access` created, BigQuery enabled in free Sandbox mode
- [x] Project 1 (SQL): complete
- [x] Project 2 (Python): complete
- [x] Project 3 (Tableau): complete
- [x] Project 4 (BigQuery + Python + Tableau): complete
- [x] Project 5 (Python + Tableau, built from real work data, rebuilt fully synthetic): complete

All 5 portfolio projects are done as of 2026-08-17.

## Important framing note for interviews
Projects 1 and 2 use public Kaggle datasets deliberately framed around realistic
telehealth/healthcare-analytics business questions, not real proprietary data. Be
upfront about that; it reads as more credible than implying otherwise. Projects 3
and 4 use real official government data (CMS, Medicaid) rather than Kaggle, worth
mentioning as a deliberate step up when it comes up. Project 4 is market-wide
Medicaid data, a proxy for industry trends, not any single company's internal
numbers, same honesty standard. Project 5 started from the user's own real
employer data and was deliberately rebuilt as fully synthetic before any of it
touched the repo, worth walking through that decision process directly in an
interview, it demonstrates data-privacy judgment, not just analysis skill. Be
ready to say what you'd do differently with real production/patient-level or
company-internal data in each case.

## Writing style for portfolio deliverables
No em dashes, and avoid stock AI-sounding phrasing (delve, leverage, robust,
seamless, landscape, underscore, moreover, furthermore, notably, genuinely,
holistic) in READMEs and other written writeups. Keep a plain, direct voice.
