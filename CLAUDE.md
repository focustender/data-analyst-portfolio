# Data Analyst Portfolio — Healthcare/Telehealth

## Goal
Build 3 interview-ready data analyst portfolio projects, healthcare/telehealth themed,
sourced from Kaggle. Timeline: ~1 week. Purpose: support a move into analytics
(currently do freelance design work + work at a coffee shop; networking toward analytics
roles). Should be able to confidently explain the build and choices in an interview.

## Skills being built
SQL, Python, Tableau Public (originally planned Power BI, switched because Power BI
Desktop isn't available on Mac — Tableau Public is Mac-native and free).

## Folder structure
```
~/Documents/portfolio/
├── 01-sql-hospital-readmissions/data/
├── 02-python-telehealth-noshow/data/
└── 03-tableau-healthcare-dashboard/data/
```

## Project 1 — SQL: Hospital Readmissions & Utilization Risk
- Dataset: Kaggle "Hospital Readmissions" (dubradave/hospital-readmissions), a
  simplified single-table cut of the Diabetes 130-US Hospitals data.
- Tool: DB Browser for SQLite (installed).
- Plan: load CSV into SQLite, split into a couple of related tables (e.g.
  patients/encounters) to practice joins, then answer: which patient segments
  (age band, prior ER visits, number of medications) are most likely to be
  readmitted within 30 days, and what would targeted outreach be worth?
- Skills to show: CTEs, window functions, aggregation, join design.

## Project 2 — Python: Telehealth-Style No-Show Prediction
- Dataset: Kaggle "Medical Appointment No Shows" (joniarroba/noshowappointments) —
  110,527 Brazilian clinic appointments with scheduling lead time, SMS reminders,
  chronic condition flags, no-show outcome.
- Tool: conda env named `portfolio` (Python 3.11, pandas, numpy, scikit-learn,
  matplotlib, seaborn, jupyterlab, sqlalchemy) — created and activated.
- Plan: EDA in pandas, engineer a "days between booking and appointment" feature,
  build/compare logistic regression vs. random forest classifiers, translate into
  an operational recommendation (e.g. who should get extra reminders).
- Framing: mirrors the kind of scheduling-optimization problem a telehealth ops
  team runs.

## Project 3 — Tableau: Healthcare Cost & Utilization Dashboard
- Dataset: Kaggle "Healthcare Dataset" (prasad22/healthcare-dataset) — ~55K
  synthetic hospital admissions with billing amount, insurance provider,
  admission type, medical condition, length of stay.
- Tool: Tableau Public (installed). Note: Tableau Public saves workbooks
  publicly by default — fine here since the data is synthetic/de-identified.
- Plan: exec-style dashboard — cost per admission by condition/payer, admission
  volume trends, length-of-stay outliers.

## Status so far
- [x] conda env `portfolio` created and activated, libraries installed
- [x] DB Browser for SQLite installed
- [x] Tableau Public installed
- [x] Kaggle account created, all 3 datasets downloaded into their `data/` folders
- [ ] Project 1 (SQL) — not started
- [ ] Project 2 (Python) — not started
- [ ] Project 3 (Tableau) — not started

## Important framing note for interviews
These are public Kaggle datasets deliberately framed around realistic
telehealth/healthcare-analytics business questions — not real proprietary data.
Be upfront about that; it reads as more credible than implying otherwise. Be
ready to say what you'd do differently with real production data.
