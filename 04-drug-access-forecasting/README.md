# Prescription Drug Access & Affordability Forecasting (BigQuery + Python + Tableau)

**Live dashboard:** [public.tableau.com/app/profile/ian.castorillo/viz/prescriptionDrugAcessAndAffordability/DrugAccessAffordability](https://public.tableau.com/app/profile/ian.castorillo/viz/prescriptionDrugAcessAndAffordability/DrugAccessAffordability)

## Overview
A single project spanning all three core analyst tools (SQL/BigQuery, Python,
Tableau) built around one question: how has the cost and demand for
prescription drugs changed since 2019 across the drug categories a
multi-specialty telehealth company like Hims & Hers actually sells, weight
loss (GLP-1s), hair loss, sexual health, and mental health, and where is
that market getting less affordable rather than more.

North star metric: **spend per prescription**, chosen because it's an
accessibility metric, not just a finance one. A rising or high cost per
script is a direct barrier to care, the same thread running through the
SMS/scholarship gap in the no-show project and the rural/metro cost gap in
the hospital dashboard project.

## Dataset
**Medicaid State Drug Utilization Data (SDUD)**, data.medicaid.gov, 2019-2024,
quarterly. This is the primary forecasting backbone: 24 real quarterly data
points per category, enough for an actual time-based forecast rather than a
fitted trend line. Each year's national file covers every drug in every
state (roughly 500MB and 5 million rows per year), filtered down to the ~15
target drugs across the 4 categories before anything touched BigQuery
(`fetch_sdud.py`, 508,750 filtered rows total).

Also pulled **CMS Medicare Part D Spending by Drug** (annual, 2020-2024) as
a secondary cross-check, one row per drug with 5 years of columns. Only 5
annual points per drug is too thin to forecast on its own, so it wasn't
used for the model, just to sanity-check the SDUD numbers against a second
government source.

Both are real official data, not Kaggle. This is market-wide Medicaid data,
a legitimate proxy for industry-level demand and cost trends in these drug
categories, not any single company's own internal numbers, worth being
upfront about the same way every other project in this portfolio is.

## Tools
- **BigQuery** (free Sandbox mode, no billing account, zero cost risk):
  data loading and the core quarterly aggregation query.
- **Python** (pandas, statsmodels): forecasting.
- **Tableau Public**: the dashboard.

## Methodology & findings

### Check trend/seasonality shape before picking a method
Plotted all 4 categories first. Shapes were clearly different:
`weight_loss` and `sexual_health` are trend-dominated with only minor
seasonality (seasonal component explains 7-8% of total variability, checked
with `statsmodels.tsa.seasonal.seasonal_decompose`, not eyeballed).
`hair_loss` and `mental_health` have real, meaningful within-year
seasonality (20-28%, a consistent Q3 peak). Used **Holt's linear trend
method** for the first pair, **Holt-Winters (trend + seasonal)** for the
second, a data-driven split rather than one model forced on all four.

### Validated before forecasting forward
Time-based train/test split (never randomly shuffled for a time series,
that lets the model see the future during training): trained on the first
20 quarters, held out all of 2024 as test. MAPE (mean absolute percentage
error) against the real actuals: `hair_loss` 3.1%, `mental_health` 2.8%,
`weight_loss` 3.1%, `sexual_health` 11.0%. The weaker sexual_health result
isn't a mystery, that category has a regime change (flat/volatile through
2021, then a much steeper decline from 2022), and a single constant-trend
method can't fully capture a trend that speeds up partway through.

### Forward forecast with real uncertainty bands
Refit each model on the full series, projected the next 4 quarters (2025)
with an 80% simulation-based uncertainty band rather than a single point
estimate. Caught and fixed a real bug here: the first version used additive
error, which produced a physically impossible negative lower bound for
sexual_health's band (cost per prescription can't be negative). Fixed by
switching to multiplicative error, which scales noise proportionally to
the level and stays positive, caught by checking the plotted range rather
than trusting the number.

### The headline finding
| category | 2019 spend/rx | 2024 spend/rx | change |
|---|---|---|---|
| sexual_health | ~$549 | ~$183 | -67%, dramatically more affordable |
| hair_loss | ~$9.74 | ~$11.31 | +16%, roughly flat |
| mental_health | ~$9.93 | ~$11.72 | +18%, roughly flat |
| weight_loss | ~$756 | ~$1,076 | +39%, getting less affordable |

Three of four categories got cheaper or held flat. Weight-loss drugs are
the exception, and it's not a small exception: cost per prescription rose
39% at the same time demand grew roughly 5x (prescription volume climbing
from ~230K to over 4.5M per quarter). No generic GLP-1s exist yet, so
there's no organic price-relief mechanism working the way it clearly did
for sexual health (generic sildenafil/tadalafil competition).

## Dashboard
Four KPI tiles (latest spend per prescription per category), a combined
trend chart indexing each category to its own 2019 baseline (so a ~$10
category and a ~$1,000 category can be compared on relative change, not
raw dollars, which would otherwise crush the small ones flat), and a
volume chart on a log scale (real magnitudes matter for the demand side,
so this one stays in raw prescription counts rather than indexed).

## Recommendation
1. **Weight-loss category needs a different response than "more
   reminders" or "more marketing."** The other three categories show that
   affordability improves on its own once market forces (generic entry,
   competition) kick in. That hasn't happened yet for GLP-1s, and won't
   until a generic exists. Anything aimed at improving access here (better
   negotiated rates, patient assistance programs, a lower-cost formulary
   alternative) needs to be deliberate, not assumed to happen naturally.
2. **The demand side and the cost side are moving in opposite directions
   for weight loss specifically**, which is worth flagging on its own:
   rising cost per script *and* rising volume at the same time means total
   spend is compounding on both fronts, a category to watch closely for
   margin and access reasons alike.
3. **Sexual health's affordability trend is worth understanding as a
   model**, not just a data point, whatever made that category's cost per
   script fall 67% (generic maturity, most likely) is the kind of dynamic
   worth tracking for when GLP-1 generics eventually arrive, so the shift
   isn't a surprise when it happens.

## Limitations & what I'd do differently with real data
- Medicaid data reflects a specific population (people covered by
  Medicaid), not the general population a company like Hims & Hers
  actually serves, mostly cash-pay or commercially insured patients. The
  *direction* of these trends (generic competition lowering cost,
  no-generic categories staying expensive) should generalize, but the
  exact dollar figures wouldn't transfer directly.
- 24 quarters is enough for a real forecast, but not a lot of history.
  With more years of data I'd want to check whether the weight_loss trend
  is still accelerating, decelerating, or actually linear, right now the
  forecast assumes the recent trend rate continues.
- This measures market-wide utilization, not a single company's actual
  patient base, prescribing patterns, or margins. A real internal version
  of this analysis would use the company's own claims/pharmacy data
  instead of a public proxy.

## Skills demonstrated
BigQuery data loading and aggregation on a real, large source dataset
(filtering ~30M national rows down to a working ~500K before it ever
touched the warehouse), Python time-series forecasting with a properly
validated methodology (trend/seasonality diagnosis before method choice,
time-based train/test split, real accuracy metrics, simulation-based
uncertainty bands), catching and fixing a real methodological bug
(impossible negative forecast bounds) rather than shipping it, Tableau
dashboard design including a deliberate choice to index rather than use
raw dollars once a scale mismatch made the first draft unreadable, and
publishing to a live, public, interactive dashboard.
