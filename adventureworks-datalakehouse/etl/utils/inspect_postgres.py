from __future__ import annotations

import os

import pandas as pd
from sqlalchemy import create_engine, text

from etl.utils.settings import load_environment, postgres_url


def main() -> None:
    load_environment()
    database = os.getenv("POSTGRES_DATABASE", "adventureworks")
    engine = create_engine(postgres_url())

    tables = pd.read_sql(
        text(
            """
            SELECT table_schema, table_name
            FROM information_schema.tables
            WHERE table_catalog = :database
              AND table_schema NOT IN ('information_schema', 'pg_catalog')
            ORDER BY table_schema, table_name
            """
        ),
        engine,
        params={"database": database},
    )

    columns = pd.read_sql(
        text(
            """
            SELECT table_schema, table_name, column_name, data_type
            FROM information_schema.columns
            WHERE table_catalog = :database
              AND table_schema NOT IN ('information_schema', 'pg_catalog')
            ORDER BY table_schema, table_name, ordinal_position
            """
        ),
        engine,
        params={"database": database},
    )

    print("=== Tables ===")
    print(tables.to_string(index=False))
    print("\n=== Columns ===")
    print(columns.to_string(index=False))


if __name__ == "__main__":
    main()
