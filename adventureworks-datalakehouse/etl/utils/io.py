from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from etl.utils.settings import METADATA_DIR


def read_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def write_parquet(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)


def read_parquet_folder(folder: Path) -> pd.DataFrame:
    files = sorted(folder.rglob("*.parquet"))
    if not files:
        return pd.DataFrame()
    return pd.concat((pd.read_parquet(file) for file in files), ignore_index=True)


def load_watermarks() -> dict[str, str]:
    path = METADATA_DIR / "watermarks.json"
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_watermarks(watermarks: dict[str, str]) -> None:
    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    path = METADATA_DIR / "watermarks.json"
    with path.open("w", encoding="utf-8") as file:
        json.dump(watermarks, file, indent=2, sort_keys=True)
