"""Combine the CMS Medicare Inpatient Hospitals files (2019-2023) into one
clean CSV for Tableau.

Source: CMS Medicare Inpatient Hospitals by Provider and Service
https://data.cms.gov/provider-summary-by-type-of-service/medicare-inpatient-hospitals/medicare-inpatient-hospitals-by-provider-and-service
"""

import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
YEARS = [2019, 2020, 2021, 2022, 2023]
OUT_PATH = DATA_DIR / "cms_inpatient_2019_2023.csv"

frames = []
for year in YEARS:
    yearly = pd.read_csv(DATA_DIR / f"cms_{year}.csv", encoding="cp1252")
    yearly["Year"] = year
    frames.append(yearly)

df = pd.concat(frames, ignore_index=True)
print(df.shape)

df = df.rename(
    columns={
        "Rndrng_Prvdr_CCN": "provider_ccn",
        "Rndrng_Prvdr_Org_Name": "provider_name",
        "Rndrng_Prvdr_City": "provider_city",
        "Rndrng_Prvdr_St": "provider_street",
        "Rndrng_Prvdr_State_FIPS": "provider_state_fips",
        "Rndrng_Prvdr_Zip5": "provider_zip",
        "Rndrng_Prvdr_State_Abrvtn": "provider_state",
        "Rndrng_Prvdr_RUCA": "ruca_code",
        "Rndrng_Prvdr_RUCA_Desc": "ruca_desc",
        "DRG_Cd": "drg_code",
        "DRG_Desc": "drg_desc",
        "Tot_Dschrgs": "total_discharges",
        "Avg_Submtd_Cvrd_Chrg": "avg_submitted_charge",
        "Avg_Tot_Pymt_Amt": "avg_total_payment",
        "Avg_Mdcr_Pymt_Amt": "avg_medicare_payment",
    }
)

# Per the CMS data dictionary, avg_total_payment includes the patient's
# copay/deductible plus any third-party coordination-of-benefits amount,
# while avg_medicare_payment is Medicare's share only. The difference is
# the non-Medicare portion of the bill, not pure out-of-pocket cost, since
# it can include a secondary payer.
df["avg_non_medicare_payment"] = df["avg_total_payment"] - df["avg_medicare_payment"]

# A rough rurality grouping off the RUCA description, for a simpler
# metro/rural split alongside the full RUCA detail. "Unknown" is its own
# category, not rural, so it's left out rather than folded into the rural
# bucket by a naive "not Metropolitan" check.
df["is_rural"] = df["ruca_desc"].apply(
    lambda desc: None if pd.isna(desc) or desc == "Unknown" else "Metropolitan" not in desc
)

df = df.dropna(subset=["ruca_desc"])
df = df.drop_duplicates()

df.to_csv(OUT_PATH, index=False)
print(f"Combined {len(df):,} rows -> {OUT_PATH}")
