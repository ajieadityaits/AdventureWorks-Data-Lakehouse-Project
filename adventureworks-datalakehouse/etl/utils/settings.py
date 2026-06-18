from __future__ import annotations

import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parents[2]
LAKE_DIR = PROJECT_ROOT / "lake"
INGEST_DIR = LAKE_DIR / "ingest"
RAW_JSON_DIR = INGEST_DIR / "raw_json"
BRONZE_DIR = LAKE_DIR / "bronze"
SILVER_DIR = LAKE_DIR / "silver"
GOLD_DIR = LAKE_DIR / "gold"
SOURCE_EXCEL_DIR = INGEST_DIR / "source_excel"
SOURCE_REVIEWS_DIR = INGEST_DIR / "source_reviews"
WAREHOUSE_DIR = PROJECT_ROOT / "warehouse"
METADATA_DIR = PROJECT_ROOT / "metadata"
CONFIG_DIR = PROJECT_ROOT / "config"


def load_environment() -> None:
    load_dotenv(PROJECT_ROOT / ".env")


def batch_date() -> str:
    return os.getenv("BATCH_DATE", date.today().isoformat())


def postgres_url() -> URL:
    load_environment()
    return URL.create(
        "postgresql+psycopg2",
        username=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", ""),
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        database=os.getenv("POSTGRES_DATABASE", "adventureworks"),
    )


def ensure_directories() -> None:
    for path in [
        BRONZE_DIR,
        SILVER_DIR,
        GOLD_DIR,
        RAW_JSON_DIR,
        SOURCE_EXCEL_DIR,
        SOURCE_REVIEWS_DIR,
        WAREHOUSE_DIR,
        METADATA_DIR,
    ]:
        path.mkdir(parents=True, exist_ok=True)
