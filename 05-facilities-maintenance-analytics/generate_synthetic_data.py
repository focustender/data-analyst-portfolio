"""Generate a synthetic preventive-maintenance work order dataset.

This is fabricated data. It's shaped to match statistical patterns
(building volume skew, per-building on-time/late reliability, technician
workload distribution, task-duration distribution, monthly volume shape)
observed in real facilities-maintenance operations, but every building
label, technician ID, and individual record is generated, not extracted
from any real company's records. No real company, building, or person is
identifiable from this file or this script.

Building volume and reliability are intentionally generated as separate,
independently-varying attributes per building, since real preventive
maintenance operations often show that the busiest buildings are not
necessarily the ones falling behind schedule, a genuinely useful
"proactive vs. reactive" signal worth preserving rather than flattening
into a single easy story.
"""

import numpy as np
import pandas as pd
from pathlib import Path

RNG = np.random.default_rng(seed=42)
BASE_DIR = Path(__file__).resolve().parent
OUT_PATH = BASE_DIR / "data" / "maintenance_work_orders.csv"

N_BUILDINGS = 22
N_TECHNICIANS = 9
MONTHS = ["January", "February", "March", "April", "May", "June"]

# Relative volume shape per building: 2 high-traffic, a mid tier, then a
# long tail of low-traffic buildings, matching the real skew (a handful of
# buildings account for a disproportionate share of total PM volume).
BUILDING_VOLUME_WEIGHTS = np.array(
    [102, 102, 80, 55, 55, 35, 34, 13, 12, 12, 12, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11],
    dtype=float,
)
# Late-completion rate per building, deliberately not correlated with
# volume, some low-volume buildings run chronically late while the
# highest-volume ones stay well-managed.
BUILDING_LATE_RATES = np.array(
    [0.16, 0.21, 0.15, 0.13, 0.16, 0.40, 0.12, 0.31, 0.42, 0.17,
     0.17, 0.36, 0.27, 0.18, 0.09, 0.09, 0.27, 0.45, 0.00, 0.55, 0.55, 0.55]
)

TECHNICIAN_WORKLOAD_WEIGHTS = np.array([0.200, 0.164, 0.156, 0.144, 0.094, 0.078, 0.067, 0.059, 0.036])

MONTHLY_VOLUME_WEIGHTS = np.array([80, 112, 133, 115, 126, 73], dtype=float)
TOTAL_RECORDS = int(MONTHLY_VOLUME_WEIGHTS.sum())

# Overall maintenance-type mix, approximating the real task-description
# breakdown (structural/envelope checks dominate, mechanical and
# electrical are secondary, a handful of smaller categories round it out).
MAINTENANCE_TYPES = [
    "Structural / Building Envelope",
    "Mechanical / Utility Systems",
    "Electrical / Lighting",
    "General Facility Inspection",
    "Plumbing / Drainage",
    "Vendor-Managed",
    "Compliance / Regulatory",
]
TYPE_BASE_PROPORTIONS = np.array([0.35, 0.15, 0.15, 0.20, 0.08, 0.04, 0.03])

building_ids = [f"Building {chr(65 + i)}" for i in range(N_BUILDINGS)]
technician_ids = [f"Technician {i + 1:02d}" for i in range(N_TECHNICIANS)]

# Shuffle building order so array position doesn't imply any ranking tied
# to a real facility's actual layout or numbering.
order = RNG.permutation(N_BUILDINGS)
building_ids = [building_ids[i] for i in order]
building_volume_weights = BUILDING_VOLUME_WEIGHTS[order]
building_late_rates = BUILDING_LATE_RATES[order]

# Each building gets its own maintenance-type profile rather than the flat
# overall mix, drawn from a Dirichlet centered on the base proportions.
# Real preventive maintenance recurs against the same fixed equipment at a
# given location, so a building heavy on mechanical infrastructure keeps
# generating mechanical work orders month after month, it isn't random
# per visit. Low concentration (x3) gives buildings real specialization
# rather than all converging on the same average mix.
building_type_profile = {
    b: RNG.dirichlet(TYPE_BASE_PROPORTIONS * 3) for b in building_ids
}

records = []
month_by_record = RNG.choice(MONTHS, size=TOTAL_RECORDS, p=MONTHLY_VOLUME_WEIGHTS / MONTHLY_VOLUME_WEIGHTS.sum())
building_by_record = RNG.choice(
    building_ids, size=TOTAL_RECORDS, p=building_volume_weights / building_volume_weights.sum()
)
technician_by_record = RNG.choice(
    technician_ids, size=TOTAL_RECORDS, p=TECHNICIAN_WORKLOAD_WEIGHTS / TECHNICIAN_WORKLOAD_WEIGHTS.sum()
)

MONTH_START = {
    "January": pd.Timestamp("2023-01-01"), "February": pd.Timestamp("2023-02-01"),
    "March": pd.Timestamp("2023-03-01"), "April": pd.Timestamp("2023-04-01"),
    "May": pd.Timestamp("2023-05-01"), "June": pd.Timestamp("2023-06-01"),
}
building_late_rate_by_id = dict(zip(building_ids, building_late_rates))

for month, building, technician in zip(month_by_record, building_by_record, technician_by_record):
    week_offset = int(RNG.integers(0, 4)) * 7
    scheduled_start = MONTH_START[month] + pd.Timedelta(days=week_offset)
    scheduled_finish = scheduled_start + pd.Timedelta(days=6)

    is_late = RNG.random() < building_late_rate_by_id[building]
    days_late = int(RNG.integers(1, 17)) if is_late else -int(RNG.integers(0, 11))
    actual_finish = scheduled_finish + pd.Timedelta(days=days_late)

    # Right-skewed task duration in minutes: most jobs are short routine
    # checks, a smaller share are longer, more involved single-visit
    # tasks, matching the real distribution's shape (median far below the
    # mean, long right tail; this is single-visit PM duration, not a
    # multi-day project).
    if RNG.random() < 0.7:
        minutes = max(1, int(RNG.normal(11, 4)))
    else:
        minutes = int(RNG.uniform(40, 151))

    maintenance_type = RNG.choice(MAINTENANCE_TYPES, p=building_type_profile[building])

    records.append({
        "building": building,
        "maintenance_type": maintenance_type,
        "technician_id": technician,
        "month": month,
        "scheduled_start": scheduled_start.date(),
        "scheduled_finish": scheduled_finish.date(),
        "actual_finish": actual_finish.date(),
        "days_late": days_late,
        "work_minutes": minutes,
        "status": "Late" if days_late > 0 else "On Time",
    })

df = pd.DataFrame(records)
OUT_PATH.parent.mkdir(exist_ok=True)
df.to_csv(OUT_PATH, index=False)
print(f"Generated {len(df):,} synthetic work orders -> {OUT_PATH}")
print(df["status"].value_counts(normalize=True).round(3))
