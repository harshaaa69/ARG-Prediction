from pathlib import Path
from contextlib import closing
import sqlite3
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT_DIR / "datasets" / "processed" / "ontologies"
DATABASE_PATH = ROOT_DIR / "backend" / "storage" / "arg_prediction.db"

DATASETS = {
    "aro": "aro_cleaned.csv",
    "mo": "mo_cleaned.csv",
    "ncbi_taxonomy": "ncbi_taxonomy_cleaned.csv",
    "ro": "ro_cleaned.csv"
}


def initialize_ontology_database():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError("Existing database not found")

    summaries = {}

    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS dataset_catalog (
                    dataset_name TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    record_count INTEGER NOT NULL,
                    column_count INTEGER NOT NULL,
                    missing_values INTEGER NOT NULL
                )
            """)

            for dataset_name, filename in DATASETS.items():
                dataset_path = DATASET_DIR / filename

                if not dataset_path.exists():
                    raise FileNotFoundError(dataset_path)

                df = pd.read_csv(
                    dataset_path,
                    dtype="string"
                )

                if df["accession"].isna().any():
                    raise ValueError(
                        f"Missing accessions in {dataset_name}"
                    )

                if df["accession"].duplicated().any():
                    raise ValueError(
                        f"Duplicate accessions in {dataset_name}"
                    )

                record_count = len(df)
                column_count = len(df.columns)
                missing_values = int(df.isna().sum().sum())

                connection.execute("""
                    INSERT INTO dataset_catalog (
                        dataset_name,
                        filename,
                        record_count,
                        column_count,
                        missing_values
                    )
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(dataset_name) DO UPDATE SET
                        filename = excluded.filename,
                        record_count = excluded.record_count,
                        column_count = excluded.column_count,
                        missing_values = excluded.missing_values
                """, (
                    dataset_name,
                    filename,
                    record_count,
                    column_count,
                    missing_values
                ))

                summaries[dataset_name] = record_count

            integrity = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            if integrity != "ok":
                raise ValueError("Database integrity check failed")

            existing_records = connection.execute(
                "SELECT COUNT(*) FROM ontology"
            ).fetchone()[0]

            if existing_records != summaries["aro"]:
                raise ValueError("Existing ARO record count mismatch")

    print("Ontology dataset catalog initialized successfully")
    print("=" * 50)

    for name, count in summaries.items():
        print(f"{name}: {count} records")

    print("=" * 50)
    print(f"Total source records: {sum(summaries.values())}")
    print(f"Existing ARO database records: {existing_records}")
    print(f"Database integrity: {integrity}")


if __name__ == "__main__":
    initialize_ontology_database()