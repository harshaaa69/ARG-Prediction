from pathlib import Path
import json
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT_DIR / "datasets" / "card_ontology" / "aro.tsv"
OUTPUT_DIR = ROOT_DIR / "datasets" / "processed"
REPORT_DIR = ROOT_DIR / "reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATASET_PATH, sep="\t")

original_count = len(df)

df = df.rename(columns={
    "Accession": "accession",
    "Name": "name",
    "Description": "description",
    "ID": "ontology_id",
    "CARD Short Name": "card_short_name"
})

text_columns = [
    "accession",
    "name",
    "description",
    "card_short_name"
]

for column in text_columns:
    df[column] = (
        df[column]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

df["ontology_id"] = pd.to_numeric(
    df["ontology_id"],
    errors="raise"
).astype("int64")

df = df.drop_duplicates().reset_index(drop=True)

invalid_accessions = int(
    (~df["accession"].str.fullmatch(r"ARO:\d+").fillna(False)).sum()
)

duplicate_accessions = int(
    df["accession"].duplicated().sum()
)

empty_values = {
    column: int(df[column].fillna("").eq("").sum())
    for column in text_columns
}

if invalid_accessions or duplicate_accessions or any(empty_values.values()):
    raise ValueError("Dataset validation failed")

output_path = OUTPUT_DIR / "card_ontology_cleaned.csv"

df.to_csv(output_path, index=False, encoding="utf-8")

summary = {
    "original_records": original_count,
    "processed_records": len(df),
    "removed_duplicate_records": original_count - len(df),
    "invalid_accessions": invalid_accessions,
    "duplicate_accessions": duplicate_accessions,
    "empty_values": empty_values,
    "missing_values": {
        column: int(value)
        for column, value in df.isna().sum().items()
    },
    "output_columns": df.columns.tolist(),
    "validation_status": "passed"
}

report_path = REPORT_DIR / "preprocessing_summary.json"

with report_path.open("w", encoding="utf-8") as file:
    json.dump(summary, file, indent=4)

print(json.dumps(summary, indent=4))
print(f"\nProcessed dataset saved to: {output_path}")
print(f"Preprocessing report saved to: {report_path}")