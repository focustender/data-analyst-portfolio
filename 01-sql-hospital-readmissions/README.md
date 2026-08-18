# Hospital Readmissions & Utilization Risk (SQL)

## Key Findings & Recommendations

**1. Prior utilization predicts readmission risk far better than age does.**
Readmission rate by age band stays in a narrow 44.2%-49.6% range, barely
moving. Prior inpatient stays and ER visits tell a completely different
story: readmit rate climbs from 39.9% at zero prior inpatient stays to
75.7% at three or more, and from 45.1% to 79.5% across the same buckets
for ER visits, both close to linear. **Recommendation:** if outreach has
to be triaged by one variable, prior utilization history should drive
that decision, not age. Age alone would misroute effort toward older
patients who aren't actually at elevated risk and miss younger patients
who are.

**2. Risk compounds when both signals are elevated, but not purely
multiplicatively.**
Crossing inpatient and ER utilization buckets pushes readmit rate as
high as 80-86% for patients elevated on both, up from 38.9% for patients
elevated on neither. The two signals are partly redundant: a patient
already high on just one carries most of the added risk on their own.
**Recommendation:** a combined utilization score adds real value over
either signal alone, but don't expect it to multiply risk cleanly, the
biggest jump comes from being elevated on anything at all.

**3. A defensible high-risk segment is worth a real outreach program.**
Encounters with 2+ prior inpatient or ER visits (16% of the dataset) run
a 69.0% readmit rate versus 42.8% for everyone else. Using illustrative
cost-avoidance assumptions from general care-transition literature (5-10%
reduction in readmissions, $10K-$15K avoided cost per case, neither
derived from this dataset), targeting this segment could mean avoiding
200-400 readmissions worth roughly $2.0M-$6.0M annually in gross avoided
cost. **Recommendation:** pilot a targeted outreach program against this
segment specifically, and treat the 5-10% effectiveness figure as a
hypothesis to validate against a real pilot cohort, not a number to plan
a budget around directly. This is gross avoided cost, not net ROI, it
doesn't account for what running the program itself costs.

**4. Before scaling outreach, check whether risk is partly an access
proxy.**
This dataset has no socioeconomic fields, so it can only speak to
clinical utilization risk. **Recommendation:** cross-reference readmission
risk against community-level income and access indicators (ZIP-code
income, insurance coverage gaps, distance to primary care) before rolling
out a purely clinical outreach program. If the high-risk segment is
disproportionately access-limited rather than just clinically severe, a
program built around "more phone calls" would under-serve the population
most likely to actually benefit, and the intervention itself would need
to be designed around the real barrier instead.

## Overview
Analysis of 25,000 hospital encounters for diabetes patients, identifying
which patient segments are most likely to be readmitted within 30 days,
and estimating the potential value of a targeted outreach program aimed
at the highest-risk group.

**Dataset:** [Hospital Readmissions](https://www.kaggle.com/datasets/dubradave/hospital-readmissions)
(Kaggle, `dubradave/hospital-readmissions`), a simplified single-table cut
of the UCI Diabetes 130-US Hospitals dataset. Public, de-identified data
used here purely to demonstrate SQL analysis on a realistic healthcare
business question, not proprietary or production data.

**Tools:** Python (pandas) for data loading/reshaping, SQLite (via DB
Browser) for analysis.

## Data model
The raw CSV had no patient identifier and stored three diagnoses as
separate wide columns. It was split into three related tables to allow
for real join practice rather than working off one flat table:

- **`encounters`**: one row per hospital stay (synthetic `encounter_id`
  primary key), with demographics, utilization counts, and the
  `readmitted` outcome.
- **`diagnoses`**: `diag_1`/`diag_2`/`diag_3` unpivoted into a long format
  (`encounter_id`, `diagnosis_rank`, `diagnosis`), producing a proper
  one-to-many relationship to `encounters`.
- **`lab_tests`**: glucose and A1C test results per encounter.

Loading/reshaping logic: [`load_data.py`](load_data.py).

## Methodology

### 1. Baseline: age
Grouped readmission rate by age band. Range was narrow (44.2%-49.6%) with
no clear trend beyond a mild increase in older bands. Age alone is a weak
predictor on its own.

### 2. Prior utilization: inpatient stays and ER visits
Bucketed `n_inpatient` and `n_emergency` (both heavily right-skewed, so
raw distributions were checked before choosing `0` / `1` / `2` / `3+`
cutoffs). Both showed a much stronger, near-linear relationship with
readmission risk:

| n_inpatient | readmit rate | n_emergency | readmit rate |
|---|---|---|---|
| 0 | 39.9% | 0 | 45.1% |
| 1 | 54.7% | 1 | 59.0% |
| 2 | 64.6% | 2 | 65.3% |
| 3+ | 75.7% | 3+ | 79.5% |

### 3. Compounding risk
Crossing both buckets (CTE + two-column `GROUP BY`) showed risk climbs
from 38.9% (0 inpatient, 0 ER) up to the 80-86% range once both are
elevated.

### 4. Risk segment & outreach value estimate
Defined a broad, defensible high-risk segment (`n_inpatient >= 2 OR
n_emergency >= 2`) to avoid overfitting to any single thin cell in the
crossed table:

| segment | encounters | readmit rate |
|---|---|---|
| high_risk | 4,002 (16%) | 69.0% |
| lower_risk | 20,998 (84%) | 42.8% |

## Limitations & what I'd do differently with real data
- This is **gross avoided cost**, not net ROI. It excludes the cost of
  actually running an outreach program. A real recommendation would need
  that cost to compute net benefit.
- The 5-10% effectiveness assumption isn't validated against this data.
  There's no "received outreach" field to test it. With real operational
  data, I'd validate against an actual pilot cohort instead of literature
  benchmarks.
- No true patient identifier exists in this dataset (each row is an
  independent encounter), so this measures readmission risk per
  encounter, not per patient. A repeat high-utilizer patient can't be
  distinguished from several different patients with similar histories.

## Future work: healthcare accessibility & income
This dataset has no socioeconomic fields, so it can only speak to
*clinical* utilization risk. With real patient data, I'd want to
cross-reference readmission risk against community-level income and
access indicators (e.g. ZIP-code median household income, insurance
type/coverage gaps, rural vs. urban facility distance, primary care
access in the patient's area) to test a different question: **is high
readmission risk partly a proxy for access barriers rather than clinical
severity alone?**

That reframes the outreach recommendation. If lower-income or
lower-access patients are disproportionately represented in the
high-risk segment, a purely clinical outreach program may under-serve
the population most likely to benefit, and the intervention itself (e.g.
transportation support, telehealth follow-ups for patients far from a
facility) would need to be designed around the actual barrier, not just
"more phone calls." This is the kind of cut I'd want to build if I had
access to linked demographic/socioeconomic data rather than a
de-identified clinical extract.

## Skills demonstrated
CTEs (including chained/multiple CTEs), window functions (`RANK()`),
joins, `GROUP BY` on single and multiple columns, `HAVING` vs `WHERE`,
conditional aggregation (`CASE WHEN` inside `SUM`), and schema design
(unpivoting wide columns into a normalized table).
