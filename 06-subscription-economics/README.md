# Subscription Economics: Hims & Hers vs. Public Telehealth Peers

*Note: this project uses real, publicly disclosed data straight from SEC filings, not a Kaggle dataset. See "About the Data" below for exactly how it was sourced.*

## Key Findings & Recommendations

**1. Revenue growth is balanced between subscriber growth and revenue per subscriber, not reliant on one lever.**
Between Q3 2024 and Q2 2026, Hims & Hers grew subscribers by 41% and revenue-per-subscriber by 37%. Because those two compound together, total revenue nearly doubled (+88%), outpacing either driver alone. **Recommendation:** this is a healthier growth profile than a company leaning on just one engine, and it's worth stating explicitly in investor or planning conversations rather than assuming growth is purely acquisition-driven.

**2. Acquisition efficiency got meaningfully worse through 2025, and the recent improvement is partly inorganic.**
Marketing dollars spent per net-new subscriber climbed from about $1,215 in Q4 2024 to a peak of about $7,255 in Q3 2025, a roughly sixfold increase, before dropping to about $854 in Q2 2026. That final number needs a caveat: Q2 2026's subscriber count includes the Eucalyptus acquisition, so the apparent efficiency gain is partly inorganic, not a sudden fix to acquisition costs. **Recommendation:** figure out why efficiency dropped in 2025 (rising ad costs, channel saturation, competitive pressure) before increasing marketing budget further, and don't treat Q2 2026 as proof the problem resolved itself.

**3. A modest revenue-per-subscriber lever is worth more than it looks, and costs nothing to acquire.**
A 1% increase in revenue-per-subscriber (about $0.92/month) is worth roughly $32 million a year at the current subscriber base, with no acquisition spend attached. Given finding #2, that is currently a cheaper growth lever than adding subscribers. **Recommendation:** prioritize bundling, upsells, and cross-category attach initiatives over incremental acquisition spend in the near term.

**4. Hims & Hers and LifeMD, the two directly comparable direct-to-consumer peers, tracked closely then diverged sharply in the most recent quarter.**
Both grew at similar indexed rates for most of the window (20-25% cumulative by Q1 2026). In Q2 2026, Hims & Hers accelerated to +41% (helped by the Eucalyptus acquisition) while LifeMD's subscriber count declined from 365,000 to 356,000, alongside a cut to their own full-year guidance. **Recommendation:** watch whether this is a company-specific issue at LifeMD or an early signal of category-wide softening, since it's an outside read on competitive pressure that Hims & Hers's own numbers alone wouldn't surface.

**5. Teladoc, the enterprise-access comparator, is a fundamentally different business and its own numbers are stalling.**
Teladoc's "members" metric counts covered lives under employer/health-plan contracts, not consumer subscribers, so it is shown as contrast rather than a peer throughout this project. Its member base grew from 93.9M to 100.3M over the window (+6.8%), but has declined for three straight quarters since peaking in Q1 2025. At a category level, that is a signal that direct-to-consumer subscription health is currently outgrowing the enterprise-access model, worth keeping in mind when Hims & Hers is compared to "telehealth" broadly rather than to its actual business model peers.

## About the Data

This project deliberately avoids a pre-packaged Kaggle CSV in favor of primary-source SEC data, pulled two different ways:

- **GAAP financials** (revenue, marketing expense, net income) were pulled programmatically from the [SEC EDGAR XBRL Company Facts API](https://data.sec.gov/api/xbrl/companyfacts/), which returns every fact a company has ever tagged in a structured, machine-readable format. `scripts/extract_financials.py` fetches this for Hims & Hers, Teladoc Health, and LifeMD and reduces it to a clean quarterly table.
- **Subscriber and member KPIs** (subscriber counts, revenue-per-subscriber) are not part of XBRL. Companies disclose them as prose in 10-Q/10-K MD&A sections and earnings press releases, so each figure in `data/subscriber_kpis.csv` was located and read individually, then cited to its exact filing URL. See `data/subscriber_kpis_README.md` for the full source notes and comparability caveats between companies.

Working with real filings instead of a cleaned dataset meant handling real inconsistencies rather than assuming they don't exist. Two of them shaped the analysis directly:

- **Q4 doesn't exist as a standalone reported quarter.** Companies report the fourth quarter only as part of their full-year 10-K figure, not as a discrete three-month fact the way Q1 through Q3 are reported in 10-Qs. Where needed, Q4 was derived as the annual total minus the sum of Q1 through Q3, which is documented and flagged as `source: derived` wherever it's used.
- **Companies don't tag the same line item the same way.** Hims & Hers, for example, reports marketing spend under a `MarketingExpense` tag that a naive search for the more common `SellingAndMarketingExpense` tag would have missed entirely, silently producing an empty series for the exact quarters this project needed. The extraction script checks a prioritized list of tag names per metric rather than assuming one name works across companies.

## Tools
- **Python** (pandas, requests via `curl`, matplotlib, seaborn, Jupyter): data extraction, cleaning, and EDA.
- **SEC EDGAR XBRL API**: structured financial data, no authentication required.
- **Manual filing research**: subscriber/member KPIs, cited to source URLs.

## Methodology & Findings

### Growth decomposition
Revenue growth was decomposed into its two components, subscriber count and revenue-per-subscriber, by comparing the first and last quarter in the window. Both grew at a similar rate (41% and 37%), and because they compound multiplicatively rather than additively, total revenue growth (88%) came in well above either component alone. This matters for how the growth story gets told: it's not "we added a lot of cheap subscribers" or "we're squeezing more out of the same base," it's both.

### Revenue-per-subscriber has two real breaks in the series
The chart isn't a smooth line: $67 to $84 to $74 to $80 to $80 to $92 across the eight quarters. Two of those inflections have a specific cause rather than being organic pricing or mix shifts. Starting Q1 2026, Hims & Hers renamed the metric from "Monthly Online Revenue per Average Subscriber" to "Monthly Revenue per Average Subscriber" and added international revenue to the base, breaking strict comparability with earlier quarters. The Q2 2026 jump to $92 includes about one month of contribution from the Eucalyptus acquisition, meaning part of that jump is inorganic. Both are flagged directly on the chart rather than left for a reader to discover on their own.

### Acquisition efficiency, computed from two independently sourced series
Marketing spend per net-new subscriber isn't disclosed anywhere. It was computed by dividing derived quarterly marketing expense (from the XBRL series) by the quarter-over-quarter change in subscriber count (from the hand-collected KPI series), joining two differently sourced datasets on quarter. The result is the sharpest finding in this project: efficiency degraded by roughly 6x through 2025 before an apparent recovery that is substantially explained by the Eucalyptus acquisition rather than a genuine fix.

### Peer comparison required ruling out a false peer first
Before comparing subscriber growth across companies, each company's underlying metric had to be checked for what it actually measures, not just its label. Hims & Hers and LifeMD both report a direct paying consumer subscriber count, comparable despite an 8x scale difference. Teladoc's "U.S. Integrated Care members" counts covered lives under B2B2C contracts at a PMPM access fee, two orders of magnitude larger in raw count and not the same kind of thing. Plotting all three on one linear axis without that check would have produced a chart that looked meaningful and wasn't. Teladoc is shown separately throughout as contrast rather than a peer.

### The dollar value of a small ARPU lever
Multiplying the latest quarter's subscriber count by revenue-per-subscriber reconstructs quarterly revenue to within about 6% of the actual reported figure (the gap is explained by average-subscriber vs. end-of-period-subscriber timing). That same multiplication turns a small rate change into a real number: a $1/month or 1% increase in revenue-per-subscriber, held flat across a year, is worth $30 to $35 million annually at the current subscriber base, with zero incremental acquisition cost.

## Limitations & what I'd do differently with real data
- This is aggregate, company-level data, not customer-level data. Net-new subscribers per quarter nets new signups against cancellations, so it cannot separate an acquisition problem from a retention problem. With real internal data, the next step would be cohort-level retention curves.
- LifeMD does not disclose revenue-per-subscriber at all, so its economics can only be compared to Hims & Hers on subscriber count, not on monetization.
- Q4 revenue and marketing figures for 2024 and 2025 are derived (full-year total minus the Q1-Q3 sum), not directly reported as a discrete quarter. This assumes no restatement of prior quarters within the fiscal year, a reasonable but not guaranteed assumption.
- Three companies is a small, non-random sample, chosen because they are the clearest public comparables in this space, not because they represent the whole telehealth or subscription-health market.
- With real internal data I'd also want channel-level acquisition spend (not just total marketing expense) to turn the acquisition-efficiency finding into a specific channel recommendation rather than a directional one.

## Skills demonstrated
Pulling and reconciling data directly from a regulatory API (SEC EDGAR XBRL) rather than a pre-cleaned dataset, including handling inconsistent tag names across companies and deriving a value (Q4) that isn't directly reported. Hand-collecting and citing primary-source data that lives in filing prose rather than structured fields. Recognizing when a metric that looks comparable across companies actually isn't, and structuring the analysis to say so explicitly instead of forcing a misleading comparison. Joining two independently sourced datasets to compute a metric neither one reports on its own (acquisition efficiency). Translating a rate metric into a dollar-value business recommendation.
