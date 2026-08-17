import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "hospital_readmissions.csv"
DB_PATH = BASE_DIR / "readmissions.db"

df = pd.read_csv(CSV_PATH)
print(df.shape)
print(df.head())
print(df.columns.tolist())

df.insert(0, "encounter_id", range(1, len(df) + 1))

encounters = df[[
  "encounter_id", "age", "time_in_hospital", "n_lab_procedures",
  "n_procedures", "n_medications", "n_outpatient", "n_inpatient",
  "n_emergency", "medical_specialty", "change", "diabetes_med",
  "readmitted"
]]

diagnoses = df.melt(
  id_vars="encounter_id",
  value_vars=["diag_1", "diag_2", "diag_3"],
  var_name="diagnosis_rank",
  value_name="diagnosis"
)

lab_tests = df[["encounter_id", "glucose_test", "A1Ctest"]]

print(encounters.shape, diagnoses.shape, lab_tests.shape)

conn = sqlite3.connect(DB_PATH)

encounters.to_sql("encounters", conn, if_exists="replace", index=False)
diagnoses.to_sql("diagnoses", conn, if_exists="replace", index=False)
lab_tests.to_sql("lab_tests", conn, if_exists="replace", index=False)

conn.close()

print("Loaded into", DB_PATH)