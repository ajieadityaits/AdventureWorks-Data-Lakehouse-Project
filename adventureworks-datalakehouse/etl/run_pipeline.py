from __future__ import annotations

from etl.extract.excel_to_bronze import extract_excel_sources
from etl.extract.postgres_to_bronze import extract_postgres_sources
from etl.extract.reviews_to_bronze import extract_review_sources
from etl.load.load_duckdb import load_gold_to_duckdb
from etl.transform.bronze_to_silver import transform_bronze_to_silver
from etl.transform.silver_to_gold import transform_silver_to_gold
from etl.utils.io import read_yaml
from etl.utils.settings import CONFIG_DIR, ensure_directories


def _uses_postgres_offline_sales() -> bool:
    config = read_yaml(CONFIG_DIR / "source_tables.yml")
    return "offline_sales" in config.get("postgres_sources", {})


def main() -> None:
    ensure_directories()
    print("=== AdventureWorks Data Lakehouse Batch Pipeline ===")
    print("[1/6] Extract PostgreSQL OLTP to Bronze")
    extract_postgres_sources()
    if _uses_postgres_offline_sales():
        print("[2/6] Skip offline sales Excel/CSV because PostgreSQL offline_sales is configured")
    else:
        print("[2/6] Extract offline sales Excel/CSV to Bronze")
        extract_excel_sources()
    print("[3/6] Extract Twitter/X review files to Bronze")
    extract_review_sources()
    print("[4/6] Transform Bronze to Silver")
    transform_bronze_to_silver()
    print("[5/6] Transform Silver to Gold")
    transform_silver_to_gold()
    print("[6/6] Load Gold to DuckDB warehouse")
    load_gold_to_duckdb()
    print("=== Batch pipeline finished ===")


if __name__ == "__main__":
    main()
