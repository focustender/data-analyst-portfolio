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
└── 03-tableau-healthcare-dashboard/data/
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

## Status so far
- [x] conda env `portfolio` created and activated, libraries installed
- [x] DB Browser for SQLite installed
- [x] Tableau Public installed
- [x] Project 1 (SQL): complete
- [x] Project 2 (Python): complete
- [x] Project 3 (Tableau): complete

All 3 portfolio projects are done as of 2026-08-17.

## Important framing note for interviews
Projects 1 and 2 use public Kaggle datasets deliberately framed around realistic
telehealth/healthcare-analytics business questions, not real proprietary data. Be
upfront about that; it reads as more credible than implying otherwise. Project 3
uses real official CMS data rather than Kaggle, worth mentioning as a deliberate
step up when it comes up. Be ready to say what you'd do differently with real
production/patient-level data in each case.

## Writing style for portfolio deliverables
No em dashes, and avoid stock AI-sounding phrasing (delve, leverage, robust,
seamless, landscape, underscore, moreover, furthermore, notably, genuinely,
holistic) in READMEs and other written writeups. Keep a plain, direct voice.
