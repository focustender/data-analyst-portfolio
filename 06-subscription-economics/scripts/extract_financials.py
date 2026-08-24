"""Extract quarterly GAAP financials from SEC XBRL companyfacts JSON into a tidy CSV.

Source: SEC EDGAR XBRL Frames API (data.sec.gov/api/xbrl/companyfacts/).
Pulls one line item at a time across whichever GAAP tag a company actually used,
since companies aren't consistent about tag names quarter to quarter.
"""
import json
from pathlib import Path
import pandas as pd

RAW_DIR = Path(__file__).parent.parent / "data" / "raw"
OUT_PATH = Path(__file__).parent.parent / "data" / "sec_quarterly_financials.csv"

COMPANIES = {
    1773751: "Hims & Hers",
    1477449: "Teladoc Health",
    948320: "LifeMD",
}

# GAAP concepts to pull, in priority order per metric (companies vary in which tag they use)
CONCEPTS = {
    "revenue": [
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "Revenues",
    ],
    "opex_total": [
        "CostsAndExpenses",
        "OperatingExpenses",
    ],
    "marketing_expense": [
        "MarketingExpense",
        "SellingAndMarketingExpense",
        "SellingGeneralAndAdministrativeExpense",
    ],
    "net_income": [
        "NetIncomeLoss",
    ],
}


def extract_concept(facts, concept_names):
    for concept in concept_names:
        node = facts.get("us-gaap", {}).get(concept)
        if node:
            return concept, node.get("units", {}).get("USD", [])
    return None, []


rows = []
for cik, company in COMPANIES.items():
    with open(RAW_DIR / f"companyfacts_{cik}.json") as f:
        data = json.load(f)
    facts = data.get("facts", {})

    for metric, concept_options in CONCEPTS.items():
        used_concept, entries = extract_concept(facts, concept_options)
        if not entries:
            continue
        for e in entries:
            # keep only clean quarterly (3-month) fiscal periods, not YTD/annual cumulative
            if e.get("form") not in ("10-Q", "10-K"):
                continue
            start = e.get("start")
            end = e.get("end")
            if not start or not end:
                continue
            days = (pd.Timestamp(end) - pd.Timestamp(start)).days
            if 80 <= days <= 100:
                period_type = "quarterly"
            elif 350 <= days <= 385:
                period_type = "annual"
            else:
                continue  # skip odd durations (e.g. 6-month or 9-month YTD cumulative)
            rows.append({
                "company": company,
                "cik": cik,
                "metric": metric,
                "concept": used_concept,
                "period_type": period_type,
                "period_start": start,
                "period_end": end,
                "fy": e.get("fy"),
                "fp": e.get("fp"),
                "form": e.get("form"),
                "value": e.get("val"),
                "filed": e.get("filed"),
            })

df = pd.DataFrame(rows)
# de-dupe: same period sometimes reported in multiple filings (10-Q then 10-K restatement) - keep latest filed
df = df.sort_values("filed").drop_duplicates(subset=["company", "metric", "period_type", "period_end"], keep="last")
df = df.sort_values(["company", "metric", "period_end"])
df.to_csv(OUT_PATH, index=False)
print(f"Wrote {len(df)} rows to {OUT_PATH}")
print(df.groupby(["company", "metric"]).size())
