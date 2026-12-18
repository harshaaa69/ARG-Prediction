from pathlib import Path
import json
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT_DIR / "datasets" / "card_ontology" / "aro.tsv"
REPORT_DIR = ROOT_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATASET_PATH, sep="\t")

summary = {
    "dataset": "CARD Antibiotic Resistance Ontology",
    "total_records": len(df),
    "total_columns": len(df.columns),
    "columns": df.columns.tolist(),
    "data_types": {
        column: str(dtype)
        for column, dtype in df.dtypes.items()
    },
    "missing_values": {
        column: int(value)
        for column, value in df.isnull().sum().items()
    },
    "duplicate_records": int(df.duplicated().sum()),
    "unique_values": {
        column: int(df[column].nunique())
        for column in df.columns
    },
    "memory_usage_kb": round(
        df.memory_usage(deep=True).sum() / 1024, 2
    )
}

report_path = REPORT_DIR / "dataset_summary.json"

with report_path.open("w", encoding="utf-8") as file:
    json.dump(summary, file, indent=4)

print(json.dumps(summary, indent=4))
print(f"\nReport saved to: {report_path}")