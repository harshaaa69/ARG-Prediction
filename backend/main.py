from backend.analytics import router as analytics_router
from contextlib import closing
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.database import get_connection, DATABASE_PATH

app = FastAPI(
    title="ARG-Prediction API",
    description="CARD Ontology Research and Analytics API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"]
)


@app.get("/")
def root():
    return {
        "project": "ARG-Prediction",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/api/health")
def health():
    if not DATABASE_PATH.exists():
        raise HTTPException(
            status_code=503,
            detail="Database not initialized"
        )

    with closing(get_connection()) as connection:
        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        total_records = connection.execute(
            "SELECT COUNT(*) FROM ontology"
        ).fetchone()[0]

    if integrity != "ok":
        raise HTTPException(
            status_code=503,
            detail="Database integrity check failed"
        )

    return {
        "status": "healthy",
        "database": "connected",
        "integrity": integrity,
        "total_records": total_records
    }

app.include_router(analytics_router)
