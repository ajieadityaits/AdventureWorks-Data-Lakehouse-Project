from __future__ import annotations

import pandas as pd
from sqlalchemy import create_engine, text

from etl.utils.io import load_watermarks, read_yaml, save_watermarks, write_parquet
from etl.utils.settings import BRONZE_DIR, CONFIG_DIR, batch_date, postgres_url


def extract_postgres_sources() -> None:
    config = read_yaml(CONFIG_DIR / "source_tables.yml")
    sources = config.get("postgres_sources", {})
    if not sources:
        print("No PostgreSQL sources configured.")
        return

    engine = create_engine(postgres_url())
    watermarks = load_watermarks()
    current_batch = batch_date()

    for source_name, source_config in sources.items():
        query = source_config["query"]
        mode = source_config.get("mode", "full")
        watermark_column = source_config.get("watermark_column")
        watermark_key = f"postgres.{source_name}.{watermark_column}"
        watermark_value = watermarks.get(watermark_key, "1900-01-01 00:00:00")

        if mode == "incremental" and watermark_column:
            query = f"SELECT * FROM ({query}) src WHERE {watermark_column} > :watermark_value"
            params = {"watermark_value": watermark_value}
        else:
            params = {}

        print(f"Extracting PostgreSQL source: {source_name}")
        df = pd.read_sql(text(query), engine, params=params)
        if df.empty:
            print(f"  - No rows extracted from {source_name}.")
            continue

        output_path = BRONZE_DIR / source_name / f"batch_date={current_batch}" / f"{source_name}.parquet"
        write_parquet(df, output_path)
        print(f"  - Wrote {len(df):,} rows to {output_path}")

        if watermark_column and watermark_column in df.columns:
            max_value = pd.to_datetime(df[watermark_column]).max()
            watermarks[watermark_key] = str(max_value)

    save_watermarks(watermarks)
