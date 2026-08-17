"""Download 6 years of Medicaid State Drug Utilization Data (SDUD) and filter
to just the drug categories relevant to this project.

Each year's national file is ~500MB / ~5M rows (every drug x every state x
every quarter). We only need ~15 specific drugs, so each year is downloaded,
filtered immediately, and the raw file is deleted rather than kept locally.

Source: data.medicaid.gov, State Drug Utilization Data.
"""

import csv
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUT_PATH = DATA_DIR / "sdud_filtered_2019_2024.csv"

YEAR_URLS = {
    2019: "https://download.medicaid.gov/data/StateDrugUtilizationData-2019.csv",
    2020: "https://download.medicaid.gov/data/sdud2020_updatedJuly2026.csv",
    2021: "https://download.medicaid.gov/data/sdud2021_updatedJuly2026.csv",
    2022: "https://download.medicaid.gov/data/sdud2022_updatedJuly2026.csv",
    2023: "https://download.medicaid.gov/data/sdud2023_updatedJuly2026.csv",
    2024: "https://download.medicaid.gov/data/sdud2024_updatedJuly2026.csv",
}

# Product Name in this data is truncated to 10 characters. Prefixes below
# were confirmed against the actual 2023 file before building this list.
CATEGORY_PREFIXES = {
    "weight_loss": ["OZEMPIC", "WEGOVY", "RYBELSUS", "MOUNJARO", "ZEPBOUND", "TRULICIT"],
    "hair_loss": ["FINASTER", "PROPECIA", "MINOXIDI"],
    "sexual_health": ["SILDENAF", "VIAGRA", "TADALAFI", "CIALIS"],
    "mental_health": ["SERTRALI", "ZOLOFT", "ESCITALO", "LEXAPRO", "FLUOXETI", "PROZAC"],
}
ALL_PREFIXES = [(cat, p) for cat, prefixes in CATEGORY_PREFIXES.items() for p in prefixes]


def categorize(product_name: str) -> str | None:
    name = product_name.strip().upper()
    for category, prefix in ALL_PREFIXES:
        if name.startswith(prefix):
            return category
    return None


def fetch_and_filter_year(year: int, url: str, writer: csv.writer, write_header: bool) -> int:
    raw_path = DATA_DIR / f"_raw_sdud_{year}.csv"
    already_downloaded = DATA_DIR / "sdud_2023_sample.csv"
    if year == 2023 and already_downloaded.exists():
        raw_path = already_downloaded
    else:
        print(f"Downloading {year}...")
        urllib.request.urlretrieve(url, raw_path)

    kept = 0
    with open(raw_path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f)
        header = next(reader)
        if write_header:
            writer.writerow(header + ["category"])
        for row in reader:
            category = categorize(row[9])  # Product Name column
            if category:
                writer.writerow(row + [category])
                kept += 1

    raw_path.unlink()
    print(f"  {year}: kept {kept:,} rows, raw file deleted")
    return kept


def main():
    total = 0
    with open(OUT_PATH, "w", newline="", encoding="utf-8") as out_f:
        writer = csv.writer(out_f)
        for i, (year, url) in enumerate(YEAR_URLS.items()):
            total += fetch_and_filter_year(year, url, writer, write_header=(i == 0))
    print(f"Done. {total:,} rows total -> {OUT_PATH}")


if __name__ == "__main__":
    main()
