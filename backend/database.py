from pathlib import Path
import sqlite3
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = ROOT_DIR / "datasets" / "processed" / "card_ontology_cleaned.csv"
DATABASE_DIR = ROOT_DIR / "backend" / "storage"
DATABASE_PATH = DATABASE_DIR / "arg_prediction.db"


def get_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

    df = pd.read_csv(DATASET_PATH)

    connection = get_connection()

    try:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS ontology (
                    accession TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL,
                    ontology_id INTEGER NOT NULL UNIQUE,
                    card_short_name TEXT NOT NULL
                )
            """)

            connection.execute("DELETE FROM ontology")

            connection.executemany("""
                INSERT INTO ontology (
                    accession,
                    name,
                    description,
                    ontology_id,
                    card_short_name
                )
                VALUES (?, ?, ?, ?, ?)
            """, df.itertuples(index=False, name=None))

            total_records = connection.execute(
                "SELECT COUNT(*) FROM ontology"
            ).fetchone()[0]

            integrity_status = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            if total_records != len(df):
                raise ValueError("Database record count mismatch")

            if integrity_status != "ok":
                raise ValueError("Database integrity check failed")

        print("Database initialized successfully")
        print(f"Database path: {DATABASE_PATH}")
        print(f"Total records: {total_records}")
        print(f"Integrity status: {integrity_status}")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()