from __future__ import annotations

import json

import pandas as pd

from etl.utils.io import write_parquet
from etl.utils.settings import BRONZE_DIR, PROJECT_ROOT, RAW_JSON_DIR, SOURCE_REVIEWS_DIR, batch_date


def _read_review_file(path):
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    if suffix == ".json":
        with path.open("r", encoding="utf-8") as file:
            payload = json.load(file)
        if isinstance(payload, dict):
            for key in ("data", "reviews", "results", "items"):
                if isinstance(payload.get(key), list):
                    return pd.json_normalize(payload[key])
            return pd.json_normalize(payload)
        return pd.json_normalize(payload)
    raise ValueError(f"Unsupported review file format: {path}")


def extract_review_sources() -> None:
    json_files = sorted(RAW_JSON_DIR.glob("*.json"))
    legacy_files = sorted(
        list(SOURCE_REVIEWS_DIR.glob("*.csv"))
        + list(SOURCE_REVIEWS_DIR.glob("*.xlsx"))
        + list(SOURCE_REVIEWS_DIR.glob("*.xls"))
        + list(SOURCE_REVIEWS_DIR.glob("*.json"))
    )
    files = json_files or legacy_files
    if not files:
        print(f"No Twitter/X review files found in {RAW_JSON_DIR} or {SOURCE_REVIEWS_DIR}.")
        return

    frames = []
    for path in files:
        print(f"Extracting review file: {path}")
        df = _read_review_file(path)
        df["source_file"] = path.name
        df["source_folder"] = str(path.parent.relative_to(PROJECT_ROOT))
        frames.append(df)

    output = pd.concat(frames, ignore_index=True)
    output_path = BRONZE_DIR / "reviews" / f"batch_date={batch_date()}" / "reviews.parquet"
    write_parquet(output, output_path)
    print(f"Wrote {len(output):,} review rows to {output_path}")
