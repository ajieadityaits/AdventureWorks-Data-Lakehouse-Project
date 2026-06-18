from __future__ import annotations

import pandas as pd

from etl.utils.io import write_parquet
from etl.utils.settings import BRONZE_DIR, SOURCE_EXCEL_DIR, batch_date


def _read_table(path):
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    return pd.read_excel(path)


def extract_excel_sources() -> None:
    files = sorted(
        list(SOURCE_EXCEL_DIR.glob("*.xlsx"))
        + list(SOURCE_EXCEL_DIR.glob("*.xls"))
        + list(SOURCE_EXCEL_DIR.glob("*.csv"))
    )
    if not files:
        print(f"No offline sales Excel/CSV files found in {SOURCE_EXCEL_DIR}.")
        return

    frames = []
    for path in files:
        print(f"Extracting offline sales file: {path.name}")
        df = _read_table(path)
        df["source_file"] = path.name
        frames.append(df)

    output = pd.concat(frames, ignore_index=True)
    output_path = BRONZE_DIR / "offline_sales" / f"batch_date={batch_date()}" / "offline_sales.parquet"
    write_parquet(output, output_path)
    print(f"Wrote {len(output):,} offline sales rows to {output_path}")
