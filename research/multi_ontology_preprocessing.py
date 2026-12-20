from pathlib import Path
import json
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT_DIR / "datasets" / "card_ontology"
OUTPUT_DIR = ROOT_DIR / "datasets" / "processed" / "ontologies"
REPORT_DIR = ROOT_DIR / "reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

datasets = {
    "aro": "aro.tsv",
    "mo": "mo.tsv",
    "ncbi_taxonomy": "ncbi_taxonomy.tsv",
    "ro": "ro.tsv"
}

column_mapping = {
    "Accession": "accession",
    "Name": "name",
    "Description": "description",
    "ID": "ontology_id",
    "CARD Short Name": "card_short_name"
}

summary = {}
total_original = 0
total_processed = 0

for dataset_name, filename in datasets.items():
    source_path = SOURCE_DIR / filename

    df = pd.read_csv(
        source_path,
        sep="\t",
        dtype="string"
    )

    original_count = len(df)
    df = df.rename(columns=column_mapping)

    for column in df.columns:
        normalized = (
            df[column]
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
        )
        df[column] = normalized.mask(normalized.eq(""))

    if df["accession"].isna().any():
        raise ValueError(
            f"Missing accessions in {dataset_name}"
        )

    if df["accession"].duplicated().any():
        raise ValueError(
            f"Duplicate accessions in {dataset_name}"
        )

    if "ontology_id" in df.columns:
        if df["ontology_id"].isna().any():
            raise ValueError(
                f"Missing ontology IDs in {dataset_name}"
            )

        if df["ontology_id"].duplicated().any():
            raise ValueError(
                f"Duplicate ontology IDs in {dataset_name}"
            )

    if df.duplicated().any():
        raise ValueError(
            f"Duplicate records in {dataset_name}"
        )

    if len(df) != original_count:
        raise ValueError(
            f"Record count mismatch in {dataset_name}"
        )

    output_path = OUTPUT_DIR / f"{dataset_name}_cleaned.csv"

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8"
    )

    summary[dataset_name] = {
        "original_records": original_count,
        "processed_records": len(df),
        "columns": df.columns.tolist(),
        "missing_values": {
            column: int(value)
            for column, value in df.isna().sum().items()
        },
        "duplicate_records": int(df.duplicated().sum()),
        "validation_status": "passed"
    }

    total_original += original_count
    total_processed += len(df)

report = {
    "total_datasets": len(datasets),
    "total_original_records": total_original,
    "total_processed_records": total_processed,
    "removed_records": total_original - total_processed,
    "datasets": summary,
    "validation_status": "passed"
}

report_path = REPORT_DIR / "multi_ontology_summary.json"

with report_path.open("w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print(json.dumps(report, indent=4))
print(f"\nProcessed datasets saved to: {OUTPUT_DIR}")
print(f"Consolidated report saved to: {report_path}")