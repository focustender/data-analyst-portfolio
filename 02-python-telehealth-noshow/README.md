# Telehealth No-Show Prediction (Python)

## Key Findings & Recommendations

**1. Lead time is the highest-leverage scheduling lever there is.**
Same-day appointments no-show at just 4.6%. Anything booked further out
climbs to 24-33%, and the gap isn't subtle. **Recommendation:** if
there's room to shift scheduling policy, encouraging shorter lead times
where clinically reasonable would do more for no-show rates than any
reminder change could.

**2. The SMS system works, and it isn't targeting low-income patients
worse. It still can't close the gap on its own.**
`scholarship` (Brazil's welfare-enrollment flag, the closest proxy this
dataset has to income) patients no-show 4 points more than everyone else
overall (23.7% vs. 19.8%). Testing this directly with a `scholarship ×
sms_received` interaction term, rather than reading it off a crosstab,
the reduction SMS delivers is close to the same percentage for both
groups. The remaining gap isn't the reminder system failing low-income
patients specifically, it's a pre-existing difference that an
equal-percentage intervention structurally can't erase.
**Recommendation:** keep the SMS system, it's genuinely effective, but
don't expect a better-targeted version of the same reminder to close the
income gap. Closing it needs something that addresses the underlying
barrier directly (transportation, time off work), not a smarter text
message.

**3. A small chronic no-show segment needs a different kind of outreach
entirely.**
Among patients with 2+ appointments, about 4% never show up at all, and
that group accounts for roughly 11% of every no-show in the dataset.
**Recommendation:** this segment isn't responding to standard reminders.
Case management or direct outreach fits them better than more SMS
volume, and treating them the same as the general no-show population
wastes effort on both sides.

**4. Chronic-condition patients are worth prioritizing in outreach, for
a different reason than expected.**
Hypertension and diabetes patients no-show *less* in a raw comparison,
but that's an age confound, hypertension prevalence goes from 0.1% at
ages 0-17 to 61.6% at 75+, tracking the no-show age gradient almost
exactly in reverse. Once age is controlled for, alcoholism and diabetes
keep a small independent effect, hypertension doesn't.
**Recommendation:** prioritize these patients in outreach anyway, not
because they're statistically more likely to no-show, but because a
missed visit costs more when someone is managing a chronic condition.
The consequence argument holds independently of the raw no-show odds.

## Overview
Analysis of 110,521 Brazilian clinic appointments, built around one
central question: does the clinic's existing SMS reminder system reach
low-income patients as effectively as everyone else? Along the way this
covers general no-show prediction (logistic regression vs. random
forest), but the accessibility question is the thesis, not an add-on.

**Dataset:** [Medical Appointment No Shows](https://www.kaggle.com/datasets/joniarroba/noshowappointments)
(Kaggle, `joniarroba/noshowappointments`). Public, de-identified data
used here to demonstrate a realistic telehealth/clinic scheduling
analysis, not proprietary or production data.

**Tools:** Python (pandas, scikit-learn) in a conda environment, Jupyter
notebooks for EDA and modeling.

## Data cleaning
Handled in [`load.py`](load.py): renamed columns to snake_case, cast
`patient_id` to a proper integer type, parsed the scheduling and
appointment timestamps, and mapped the `no_show` Yes/No field to 1/0.

The main engineered feature is `lead_days`, the gap between when an
appointment was booked and when it happened. Both dates are normalized
to midnight before subtracting, so a same-day booking comes out as 0
rather than a small negative number from leftover time-of-day noise in
the raw timestamps. A handful of rows had negative lead time or
`age == -1`, both data-entry errors rather than real cases, and were
dropped along with duplicates.

## EDA: what actually predicts a no-show

Full detail and reasoning for every step is in
[`notebooks/01_eda.ipynb`](notebooks/01_eda.ipynb). Summary:

**Baseline:** 20.2% of appointments end in a no-show.

**Lead time is the dominant driver.** Same-day appointments no-show at
just 4.6%, versus 24-33% for anything booked in advance. Bucketed by
operational meaning (same-day / 1-7 days / 8-30 days / 31+ days) rather
than quartiles, since a same-day booking structurally can't receive an
SMS reminder at all.

**SMS reminders work, but only once there's lead time to use them.** SMS
receipt is 0% for same-day appointments (a structural fact, not a
targeting gap) and 36-62% otherwise. Checked the effect within each
lead-time bucket to avoid that confound: negligible for 1-7 day bookings
(~0.6 points), a real 6-7 point reduction for anything booked 8+ days
out.

**The accessibility gap is real.** `scholarship` flags enrollment in
Bolsa Família, Brazil's welfare program for low-income families, the
closest thing this dataset has to a socioeconomic indicator. Scholarship
patients no-show 4 points more than everyone else overall (23.7% vs
19.8%). SMS's point reduction is at least as large for this group, but
their higher starting rate means the gap never closes: in the 8-30 day
bucket, scholarship patients who received an SMS still no-show at 34.8%,
worse than non-scholarship patients who got no reminder at all (34.7%).

**Chronic conditions looked protective at first, but that's an age
confound.** Hypertension and diabetes patients no-show less in the raw
comparison, but hypertension prevalence goes from 0.1% at ages 0-17 to
61.6% at 75+, tracking the no-show age gradient almost exactly in
reverse. Age is the real driver here, not the condition itself. The
consequence argument still holds independently: a missed appointment
costs more for someone managing a chronic condition, whatever their
baseline odds of missing it.

**Neighbourhood shows a real ~2x spread** (14.6% to 28.9% across
neighbourhoods with 200+ appointments) that this dataset can't explain
on its own. I looked into whether real income data exists for these
neighbourhoods in Vitória (where this data is from) and found a
legitimate source, a 2012 state government report with per-neighbourhood
census income. The public version of that report turned out to be a
reduced edition that references the income table without including it,
and the city's live data portal has the numbers but only through an
interactive dashboard, not something scriptable. That's a documented
dead end rather than an assumption, and it did surface two useful
anecdotes: Santos Dumont (the highest no-show neighbourhood in this
dataset) has one of the city's highest rates of mortgage-free
homeownership, which complicates a simple "poorer areas no-show more"
reading.

**A small chronic no-show segment exists.** Among patients with 2+
appointments, about 4% never show up at all, and they account for
roughly 11% of every no-show in the dataset. Most no-shows still come
from patients with mixed, occasional behavior, so this doesn't change
the main recommendation, but it's a distinct group that likely isn't
responding to standard reminders and would need a different kind of
outreach.

## Modeling

Full detail in [`notebooks/02_modeling.ipynb`](notebooks/02_modeling.ipynb).

Since `patient_id` shows repeat patients (62,298 unique patients across
110,521 appointments), the train/test split is grouped by patient so no
one's appointment history leaks across both sets.

Logistic regression and random forest came out essentially tied on
ROC-AUC (0.720 vs 0.719). Random forest's usual advantage is picking up
nonlinear relationships automatically, but those were already handled by
hand during feature engineering (bucketing lead time and age instead of
using them raw), so there wasn't much left for the extra model
complexity to buy. With performance tied, I went with logistic
regression: its coefficients are directly interpretable as odds ratios,
which is more useful to a clinic ops team than a 300-tree ensemble with
similar accuracy.

`neighbourhood` was deliberately left out of the model's features
despite having real predictive power in the EDA. Using it to score
individual risk would let the model implicitly encode socioeconomic
status through geography, which isn't something I wanted a no-show risk
score to do quietly.

The odds ratios mostly confirm the EDA and add one useful refinement:
lead time dominates by far, `scholarship` carries 1.29x higher odds even
after controlling for everything else, and SMS holds its ~19% risk
reduction in the full model. Chronic conditions split apart once age is
properly controlled for: alcoholism and diabetes keep a small
independent effect, hypertension doesn't. A new signal, `has_handicap`,
comes in at 1.23x higher odds, fitting the same accessibility story: a
mobility barrier that's separate from income.

The sharpest finding came from adding a `scholarship × sms_received`
interaction term to test the accessibility claim directly instead of
just reading it off a crosstab. That interaction term came back at
essentially 1.0, meaning SMS gives scholarship and non-scholarship
patients close to the same proportional risk reduction. The gap that
remains after SMS isn't the reminder system failing low-income patients
specifically. It's a pre-existing risk difference that an
equal-percentage intervention can't erase on its own.

## Limitations & what I'd do differently with real data
- `scholarship` is a decent socioeconomic proxy, but it's a single
  binary flag. Real income or benefits data would let this analysis
  measure the gap in degrees instead of just presence/absence.
- The neighbourhood-level income data exists but wasn't accessible in a
  form I could actually join to this dataset within the project's scope.
  With more time, or with access to the full (non-reduced) version of
  the government report, this could become a real quantitative
  cross-reference instead of two anecdotes.
- This is a single clinic system's data from one point in time. Real
  operational data would let the SMS effect be validated against an
  actual A/B test rather than inferred from an observational comparison.
- ROC-AUC of 0.72 means there's real signal but also real unexplained
  variance. A lot of no-show behavior comes down to one-off
  circumstances (a sick kid, a car problem) that no scheduling or
  demographic feature can predict, and that's expected, not a modeling
  failure to fix.

## Skills demonstrated
Data cleaning and feature engineering (including catching and fixing a
train/test bucket-edge inconsistency bug before it became a real
problem), confounding checks (SMS vs. lead time, chronic conditions vs.
age), grouped train/test splitting to prevent patient-level leakage,
logistic regression and random forest comparison, odds-ratio
interpretation, interaction-term testing, and an explicit fairness
decision about which features a risk model should and shouldn't use.
