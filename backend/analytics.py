from contextlib import closing
from fastapi import APIRouter, HTTPException
from backend.database import get_connection

router = APIRouter(
    prefix="/api/analytics",
    tags=["Dataset Analytics"]
)


@router.get("/summary")
def dataset_summary():
    with closing(get_connection()) as connection:
        catalog_exists = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'dataset_catalog'
        """).fetchone()

        if catalog_exists is None:
            raise HTTPException(
                status_code=503,
                detail="Dataset catalog not initialized"
            )

        rows = connection.execute("""
            SELECT
                dataset_name,
                record_count,
                column_count,
                missing_values
            FROM dataset_catalog
            ORDER BY record_count DESC
        """).fetchall()

    total_records = sum(row["record_count"] for row in rows)
    total_missing = sum(row["missing_values"] for row in rows)

    total_cells = sum(
        row["record_count"] * row["column_count"]
        for row in rows
    )

    datasets = []

    for row in rows:
        cells = row["record_count"] * row["column_count"]

        datasets.append({
            "dataset": row["dataset_name"],
            "records": row["record_count"],
            "attributes": row["column_count"],
            "missing_values": row["missing_values"],
            "record_percentage": round(
                row["record_count"] / total_records * 100, 2
            ) if total_records else 0,
            "completeness_percentage": round(
                (cells - row["missing_values"]) / cells * 100, 2
            ) if cells else 0
        })

    return {
        "total_datasets": len(rows),
        "total_records": total_records,
        "total_cells": total_cells,
        "total_missing_values": total_missing,
        "overall_completeness": round(
            (total_cells - total_missing) / total_cells * 100, 2
        ) if total_cells else 0,
        "datasets": datasets
    }