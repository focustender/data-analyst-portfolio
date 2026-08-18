# Hospital Cost & Rurality Dashboard (Tableau)

## Key Findings & Recommendations

**1. Rural hospitals cost meaningfully less per admission, and that gap
needs a real driver before it becomes a policy answer.**
Metropolitan hospitals average roughly $80K per admission, rural
hospitals roughly $47K, a real, reliable gap backed by the full weight
of the dataset on both sides, not an artifact of a thin sample.
**Recommendation:** don't treat this as purely geographic. With real
patient-level data, I'd want to control for case-mix (rural hospitals
may simply see fewer complex cases) and facility scale before deciding
whether this gap reflects an access problem, a cost-efficiency story, or
both. The recommendation changes depending on which it is: an access
story points toward rural capacity investment, a case-mix story doesn't.

**2. Cost by diagnosis should be ranked by volume-weighted exposure, not
by sticker price.**
Weighted average charge ranges from roughly $13K to over $2M by
diagnosis group. Extensive burns treatment topped the ranking ahead of
CAR-T cell immunotherapy, not because it costs more per case, but
because it happens at meaningfully higher volume.
**Recommendation:** use the volume-weighted ranking, not raw per-case
cost, to prioritize where cost-containment or care-pathway review
efforts actually pay off. A rare, expensive procedure and a common,
moderately expensive one can carry the same total cost exposure, and
only the weighted view shows that.

**3. Inpatient volume still hasn't recovered from its 2020 drop, and
that's a planning number, not just a historical footnote.**
National Medicare inpatient discharges dropped from 6.96M in 2019 to
5.61M in 2020, and were still at 4.96M by 2023, below the pandemic low
five years later. **Recommendation:** use 2019 as the demand-recovery
benchmark for capacity planning, not current volume. If current volume
still understates real demand rather than reflecting a permanent shift
in care patterns, planning against today's numbers alone risks
under-building for a rebound that current volume hasn't confirmed either
way.

## Overview
An exec-style dashboard built around one real question: how much does
inpatient cost vary by diagnosis and by how rural or urban a hospital
is, using official federal Medicare data rather than a synthetic Kaggle
set. Covers 2019-2023, which also happens to capture the COVID-era drop
in hospital admissions and its slow recovery.

## Dataset
The project started from the originally planned Kaggle "Healthcare
Dataset" (prasad22/healthcare-dataset), but profiling it showed billing
amount and length of stay were essentially random per row, uncorrelated
with medical condition, insurance provider, or admission type (mean
billing varied by only about $645 across all 6 conditions on a ~$25,500
base). There was no real relationship to build a cost dashboard around,
so the dataset was swapped for **CMS Medicare Inpatient Hospitals by
Provider and Service** (data.cms.gov), official federal data on Medicare
fee-for-service inpatient discharges. Combined 2019-2023: about 790,000
rows covering 2,945-3,198 hospitals (depending on the year), 534
diagnosis groups (DRGs), all 50 states, and a real Rural-Urban Commuting
Area (RUCA) classification per hospital.

Trade-off from the switch: this dataset is Medicare fee-for-service
only, so there's no multi-payer comparison, and it's aggregated at the
hospital/DRG level rather than individual patient encounters, so there's
no length-of-stay field. Both were part of the original plan and were
dropped rather than forced.

**Tools:** Tableau Public. Fine to publish this kind of data publicly
since it's de-identified, aggregate, and already public government data,
not patient-level.

## Data prep
Handled in [`load_data.py`](load_data.py): combines the 5 yearly CSVs,
adds a `Year` column, and derives two fields:

- `avg_non_medicare_payment` = total payment minus Medicare's share. Per
  the official CMS data dictionary, the total payment field includes the
  patient's copay/deductible plus any third-party coordination-of-benefits
  payment, so this isn't pure out-of-pocket cost, it's patient
  cost-sharing plus any secondary payer amount. Named and described
  precisely rather than calling it "out-of-pocket."
- `is_rural`, a simplified metro/rural flag off the RUCA description.
  Rows where RUCA is "Unknown" are set to null rather than folded into
  either bucket, since "Unknown" means missing classification, not
  rural.

The combined output file is about 224MB, over GitHub's 100MB file limit,
so it's gitignored. The 5 yearly source files (about 40MB each) are
committed and `load_data.py` regenerates the combined file locally.

## Methodology

### Weighted averages, not simple averages
Each row in this dataset is already an average (the average charge for
one DRG at one hospital), computed from however many discharges happened
there. A simple average across rows would treat an 11-discharge DRG the
same as a 5,000-discharge one, which isn't the real national average
charge per discharge. Every cost figure in the dashboard uses a
discharge-weighted average instead:
```
SUM(Avg Charge * Total Discharges) / SUM(Total Discharges)
```

### The rurality breakdown needed a correction
RUCA has 15 categories, but most of them are extremely thin: one
category was backed by a single hospital and 33 total discharges across
all 5 years combined, several others had fewer than 10 hospitals. A bar
chart built on all 15 categories would have been mostly noise dressed up
as geographic variation, the same "watch for thin cells" problem as the
neighbourhood breakdown in the no-show project. The dashboard uses a
simpler metro-vs-rural split instead, a real, reliable gap backed by the
full weight of the dataset on both sides.

## Dashboard
Four KPI tiles (total discharges, weighted average charge, weighted
average non-Medicare payment, hospital count), the cost-by-DRG and
cost-by-rurality charts, the multi-year volume trend, and state/year
filters that control every panel at once.

![Dashboard screenshot](dashboard_screenshot.png)

The finished workbook is in [`HospitalCost_Rurality20192023.twbx`](HospitalCost_Rurality20192023.twbx).
It isn't published to a live Tableau Public link: the app hit a
reproducible bug where the "not an extract yet" error dialog couldn't be
dismissed without closing the entire workbook, no matter which dismiss
method was tried, across a full app restart. Rather than keep fighting
someone else's software bug, the workbook was saved locally and exported
as an image instead. The dashboard itself is complete, correct, and
fully interactive if opened in Tableau, this was purely a
publishing-mechanics snag.

## Limitations & what I'd do differently with real data
- Medicare fee-for-service only. Real hospital data would include
  Medicare Advantage, Medicaid, private insurance, and uninsured
  patients, all excluded here, and likely a different cost/rurality
  picture for each.
- Hospital/DRG-level aggregates, not patient encounters, so there's no
  length-of-stay field and no way to look at individual patient
  outcomes.
- The rurality finding is a real, large gap, but this data can't say how
  much of it is case-mix (rural hospitals may see fewer complex cases),
  cost of living, facility scale, or an actual access/equity story. With
  real data I'd want to control for case severity before treating the
  gap as purely geographic.
- `avg_non_medicare_payment` bundles patient cost-sharing with any
  third-party payment, not a clean read on what patients themselves pay.

## Skills demonstrated
Data source evaluation and a deliberate dataset switch after profiling
showed the original had no real signal, sourcing from an official
government API instead of Kaggle, weighted-average calculated fields,
catching and correcting a thin-sample-size chart before it went into the
final dashboard, multi-year data combination, dashboard design (KPI
tiles, cross-filtering, layout troubleshooting), and a git repo fix
(this portfolio folder had accidentally been nested inside an unrelated
repo rooted at the home directory, re-initialized as its own clean repo
before committing anything).
