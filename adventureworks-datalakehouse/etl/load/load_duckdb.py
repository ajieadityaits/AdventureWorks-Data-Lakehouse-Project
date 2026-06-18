from __future__ import annotations

import duckdb

from etl.utils.settings import GOLD_DIR, WAREHOUSE_DIR


def load_gold_to_duckdb() -> None:
    database_path = WAREHOUSE_DIR / "adventureworks_lakehouse.duckdb"
    parquet_files = sorted(GOLD_DIR.glob("*.parquet"))
    if not parquet_files:
        print("No Gold parquet files found. DuckDB load skipped.")
        return

    with duckdb.connect(str(database_path)) as con:
        for parquet_path in parquet_files:
            table_name = parquet_path.stem
            con.execute(f"DROP TABLE IF EXISTS {table_name}")
            con.execute(
                f"""
                CREATE TABLE {table_name} AS
                SELECT * FROM read_parquet(?)
                """,
                [str(parquet_path)],
            )
            count = con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
            print(f"Loaded {table_name}: {count:,} rows")

        existing = con.execute("SHOW TABLES").fetchdf()["name"].tolist()
        if {"fact_sales", "dim_time", "dim_product"}.issubset(existing):
            con.execute(
                """
                CREATE OR REPLACE VIEW vw_sales_summary AS
                SELECT
                    fs.sales_channel,
                    dt.year,
                    dt.month,
                    dp.product_name,
                    SUM(fs.order_qty) AS total_qty,
                    SUM(fs.line_total) AS total_sales
                FROM fact_sales fs
                LEFT JOIN dim_time dt ON fs.time_key = dt.time_key
                LEFT JOIN dim_product dp ON fs.product_id = dp.product_id
                GROUP BY 1, 2, 3, 4
                """
            )

        if {"fact_review", "dim_time", "dim_product"}.issubset(existing):
            con.execute(
                """
                CREATE OR REPLACE VIEW vw_review_summary AS
                SELECT
                    dt.year,
                    dt.month,
                    dp.product_name,
                    fr.sentiment_label,
                    COUNT(*) AS review_count,
                    AVG(fr.sentiment_score) AS avg_sentiment_score
                FROM fact_review fr
                LEFT JOIN dim_time dt ON fr.time_key = dt.time_key
                LEFT JOIN dim_product dp ON fr.product_id = dp.product_id
                GROUP BY 1, 2, 3, 4
                """
            )

    print(f"DuckDB warehouse ready: {database_path}")
