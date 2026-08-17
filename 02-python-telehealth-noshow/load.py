"""Clean the Kaggle Medical Appointment No-Shows dataset.

Reads data/KaggleV2-May-2016.csv, fixes known data-quality issues, engineers
the scheduling-lead-time feature, and writes data/cleaned_noshow.csv.
"""

import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "data" / "KaggleV2-May-2016.csv"
CLEAN_PATH = BASE_DIR / "data" / "cleaned_noshow.csv"

df = pd.read_csv(RAW_PATH)
print(df.shape)

df = df.rename(
    columns={
        "PatientId": "patient_id",
        "AppointmentID": "appointment_id",
        "Gender": "gender",
        "ScheduledDay": "scheduled_day",
        "AppointmentDay": "appointment_day",
        "Age": "age",
        "Neighbourhood": "neighbourhood",
        "Scholarship": "scholarship",
        "Hipertension": "hypertension",
        "Diabetes": "diabetes",
        "Alcoholism": "alcoholism",
        "Handcap": "handicap",
        "SMS_received": "sms_received",
        "No-show": "no_show",
    }
)

df["patient_id"] = df["patient_id"].astype("int64")
df["scheduled_day"] = pd.to_datetime(df["scheduled_day"])
df["appointment_day"] = pd.to_datetime(df["appointment_day"])
df["no_show"] = df["no_show"].map({"Yes": 1, "No": 0})

# Lead time in whole days, floored to the appointment date so same-day
# bookings (the vast majority of rows) come out as 0 rather than negative
# from the scheduled_day time-of-day component.
df["lead_days"] = (
    df["appointment_day"].dt.normalize() - df["scheduled_day"].dt.normalize()
).dt.days

# A handful of rows have negative lead time (appointment logged before the
# scheduling timestamp) and one has age == -1 — both are data-entry errors
# in the source file, not real cases.
df = df[df["lead_days"] >= 0]
df = df[df["age"] >= 0]

df = df.drop_duplicates()

df.to_csv(CLEAN_PATH, index=False)
print(f"Cleaned {len(df):,} rows -> {CLEAN_PATH}")
