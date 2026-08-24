# Subscriber/Member KPI Data: Source Notes

`subscriber_kpis.csv` is hand-compiled from primary sources: SEC 10-Q/10-K filings and SEC-filed 8-K earnings press release exhibits (data.sec.gov / sec.gov), plus one GlobeNewswire wire release where a matching SEC exhibit wasn't located in time. Every row cites the exact filing URL it came from. This is not XBRL structured data. These KPIs live in filing prose (MD&A sections and press releases), so each figure was located and read individually, not queried from an API.

## What each company's metric actually measures

**Hims & Hers: "Subscribers"**
A direct paying consumer subscription count across the whole platform (weight loss, hair, sexual health, mental health, etc.). Hims & Hers also discloses "Monthly Online Revenue per Average Subscriber," the actual consumer-paid revenue rate. This is the cleanest, most literal "subscriber" metric of the three.

**LifeMD: "Active telehealth subscribers"**
Also a direct paying consumer subscriber count, same D2C model as Hims & Hers, just at much smaller scale (~270K-365K vs. Hims & Hers's ~2.0M-2.9M over the same period). LifeMD does not disclose a revenue-per-subscriber KPI the way Hims & Hers does, so that column is blank for LifeMD by design, not a missed lookup. Note: LifeMD's 10-Qs separately disclose a "Weight Management Program" subscriber count (75K-108K), which is a subset of total active subscribers, not the total. The CSV uses the total figure from earnings press releases.

**Teladoc Health: "U.S. Integrated Care members"**
Structurally a different thing, not a smaller or bigger version of the same thing. This counts covered lives under B2B2C contracts: employers and health plans pay Teladoc a per-member-per-month (PMPM) access fee for their population to have access to Teladoc's services, whether or not any given member actually uses it that month. That's why the numbers are two orders of magnitude larger (93M-103M) than Hims & Hers or LifeMD, and why "Revenue per U.S. Integrated Care Member" (~$1.27-$1.41/month) looks nothing like Hims & Hers's ~$67-$92/month. It's an enterprise access fee, not a consumer subscription price.

## Comparability guidance for the analysis

Treat Hims & Hers and LifeMD as the directly comparable pair (same D2C consumer-subscription model, different scale) and Teladoc as *contrast*, not a peer on the same axis. A chart plotting all three subscriber counts on one linear y-axis would be misleading without calling this out. That mismatch is itself a legitimate finding worth stating explicitly in the write-up, not something to normalize away silently.

## Known gaps (left blank rather than estimated)

- Hims & Hers and Teladoc: Q4 2024 and Q4 2025 revenue-per-subscriber/member figures are blank. Both companies' 10-Ks disclose only a full-year average for that metric, not an isolated Q4 rate, so backing out a clean Q4-only number isn't possible from what's disclosed.
- LifeMD: revenue-per-subscriber is blank for all quarters, not disclosed as a discrete KPI in any filing or press release found.
