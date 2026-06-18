from __future__ import annotations

import re

import pandas as pd

from etl.utils.io import read_parquet_folder, write_parquet
from etl.utils.settings import BRONZE_DIR, SILVER_DIR


def _snake_case(value: str) -> str:
    value = re.sub(r"[^0-9a-zA-Z]+", "_", value.strip())
    value = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", value)
    return value.strip("_").lower()


def _standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [_snake_case(str(column)) for column in df.columns]
    return df


def _clean_common(df: pd.DataFrame) -> pd.DataFrame:
    df = _standardize_columns(df)
    df = df.drop_duplicates()
    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].astype(str).str.strip()
        df[column] = df[column].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
    return df


def _normalize_sales_columns(df: pd.DataFrame, default_channel: str) -> pd.DataFrame:
    rename_map = {
        "orderqty": "order_qty",
        "qty": "order_qty",
        "quantity": "order_qty",
        "unitprice": "unit_price",
        "price": "unit_price",
        "linetotal": "line_total",
        "total": "line_total",
        "salesperson_name": "salesperson",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})
    if "sales_channel" not in df.columns:
        df["sales_channel"] = default_channel
    if "order_date" in df.columns:
        df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    for column in ["order_qty", "unit_price", "line_total"]:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")
    if "line_total" not in df.columns and {"order_qty", "unit_price"}.issubset(df.columns):
        df["line_total"] = df["order_qty"] * df["unit_price"]
    return df


def _normalize_reviews(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {
        "id": "review_id",
        "tweet_id": "review_id",
        "tweet": "review_text",
        "tweet_text": "review_text",
        "text": "review_text",
        "full_text": "review_text",
        "content": "review_text",
        "created": "created_at",
        "created_date": "created_at",
        "created_time": "created_at",
        "date": "created_at",
        "user": "username",
        "user_name": "username",
        "user_username": "username",
        "screen_name": "username",
        "platform": "source_platform",
        "source": "source_platform",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})
    if "created_at" in df.columns:
        df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    if "review_id" not in df.columns:
        df["review_id"] = range(1, len(df) + 1)
    if "source_platform" not in df.columns:
        df["source_platform"] = "Twitter/X"
    return df


def transform_bronze_to_silver() -> None:
    sources = {
        "online_sales": ("sales_online", "Online Retail"),
        "offline_sales": ("sales_offline", "Store/Salesperson"),
        "reviews": ("reviews", None),
        "product": ("product", None),
    }

    for bronze_name, (silver_name, default_channel) in sources.items():
        df = read_parquet_folder(BRONZE_DIR / bronze_name)
        if df.empty:
            print(f"Skipping Silver transform for {bronze_name}: no Bronze data.")
            continue

        df = _clean_common(df)
        if bronze_name in {"online_sales", "offline_sales"}:
            df = _normalize_sales_columns(df, default_channel or "Unknown")
        elif bronze_name == "reviews":
            df = _normalize_reviews(df)

        output_path = SILVER_DIR / f"{silver_name}.parquet"
        write_parquet(df, output_path)
        print(f"Wrote Silver table {silver_name}: {len(df):,} rows")
