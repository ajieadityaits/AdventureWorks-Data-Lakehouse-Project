from __future__ import annotations

import hashlib

import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from etl.utils.io import write_parquet
from etl.utils.settings import GOLD_DIR, SILVER_DIR


def _read_silver(name: str) -> pd.DataFrame:
    path = SILVER_DIR / f"{name}.parquet"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path)


def _stable_key(*values) -> int:
    raw = "|".join("" if pd.isna(value) else str(value) for value in values)
    return int(hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12], 16)


def _coalesce_columns(df: pd.DataFrame, candidates: list[str], output: str) -> pd.DataFrame:
    existing = [column for column in candidates if column in df.columns]
    if existing and output not in df.columns:
        df[output] = df[existing].bfill(axis=1).iloc[:, 0]
    return df


def _build_dim_time(dates: pd.Series) -> pd.DataFrame:
    dates = pd.to_datetime(dates, errors="coerce").dropna().drop_duplicates().sort_values()
    dim = pd.DataFrame({"date": dates.dt.date})
    if dim.empty:
        return dim
    dim["time_key"] = pd.to_datetime(dim["date"]).dt.strftime("%Y%m%d").astype(int)
    dim["year"] = pd.to_datetime(dim["date"]).dt.year
    dim["quarter"] = pd.to_datetime(dim["date"]).dt.quarter
    dim["month"] = pd.to_datetime(dim["date"]).dt.month
    dim["month_name"] = pd.to_datetime(dim["date"]).dt.month_name()
    dim["day"] = pd.to_datetime(dim["date"]).dt.day
    return dim[["time_key", "date", "year", "quarter", "month", "month_name", "day"]]


def _sentiment_label(score: float) -> str:
    if score >= 0.05:
        return "Positive"
    if score <= -0.05:
        return "Negative"
    return "Neutral"


def transform_silver_to_gold() -> None:
    online = _read_silver("sales_online")
    offline = _read_silver("sales_offline")
    products = _read_silver("product")
    reviews = _read_silver("reviews")

    sales = pd.concat([online, offline], ignore_index=True)
    if not sales.empty:
        sales = _coalesce_columns(sales, ["sales_order_id", "order_id", "invoice_id"], "sales_id")
        sales = _coalesce_columns(sales, ["customer_id", "customer_key"], "customer_id")
        sales = _coalesce_columns(sales, ["product_id", "product_key"], "product_id")
        if "order_date" in sales.columns:
            sales["order_date"] = pd.to_datetime(sales["order_date"], errors="coerce")
            sales["time_key"] = sales["order_date"].dt.strftime("%Y%m%d")
            sales["time_key"] = pd.to_numeric(sales["time_key"], errors="coerce").astype("Int64")
        else:
            sales["time_key"] = pd.NA

        product_columns = ["product_id", "product_name"]
        product_from_sales = sales[[column for column in product_columns if column in sales.columns]].drop_duplicates()
        if not products.empty:
            product_dim = pd.concat([products, product_from_sales], ignore_index=True, sort=False)
        else:
            product_dim = product_from_sales
        if not product_dim.empty:
            if "product_id" not in product_dim.columns:
                product_dim["product_id"] = product_dim.apply(lambda row: _stable_key(row.get("product_name")), axis=1)
            product_dim = product_dim.drop_duplicates(subset=["product_id"])
            write_parquet(product_dim, GOLD_DIR / "dim_product.parquet")

        customer_cols = [column for column in ["customer_id", "customer_name"] if column in sales.columns]
        if customer_cols:
            dim_customer = sales[customer_cols].drop_duplicates()
            write_parquet(dim_customer, GOLD_DIR / "dim_customer.parquet")

        if "salesperson" in sales.columns:
            dim_salesperson = sales[["salesperson"]].dropna().drop_duplicates()
            dim_salesperson["salesperson_key"] = dim_salesperson["salesperson"].apply(_stable_key)
            dim_salesperson = dim_salesperson[["salesperson_key", "salesperson"]]
            write_parquet(dim_salesperson, GOLD_DIR / "dim_salesperson.parquet")
            sales["salesperson_key"] = sales["salesperson"].apply(_stable_key)

        fact_columns = [
            "sales_id",
            "time_key",
            "product_id",
            "customer_id",
            "salesperson_key",
            "sales_channel",
            "order_qty",
            "unit_price",
            "line_total",
        ]
        fact_sales = sales[[column for column in fact_columns if column in sales.columns]].copy()
        write_parquet(fact_sales, GOLD_DIR / "fact_sales.parquet")

    if not reviews.empty:
        analyzer = SentimentIntensityAnalyzer()
        reviews = _coalesce_columns(reviews, ["product_id", "product_key"], "product_id")
        if "review_text" not in reviews.columns:
            raise ValueError("Review data must contain review_text, tweet_text, tweet, or text column.")
        reviews["review_text"] = reviews["review_text"].fillna("").astype(str)
        reviews["sentiment_score"] = reviews["review_text"].apply(lambda text: analyzer.polarity_scores(text)["compound"])
        reviews["sentiment_label"] = reviews["sentiment_score"].apply(_sentiment_label)
        if "created_at" in reviews.columns:
            reviews["created_at"] = pd.to_datetime(reviews["created_at"], errors="coerce")
            reviews["time_key"] = reviews["created_at"].dt.strftime("%Y%m%d")
            reviews["time_key"] = pd.to_numeric(reviews["time_key"], errors="coerce").astype("Int64")
        else:
            reviews["time_key"] = pd.NA

        if "review_id" not in reviews.columns:
            reviews["review_id"] = range(1, len(reviews) + 1)
        if "source_platform" not in reviews.columns:
            reviews["source_platform"] = "Twitter/X"

        dim_review_source = reviews[["source_platform"]].drop_duplicates()
        dim_review_source["review_source_key"] = dim_review_source["source_platform"].apply(_stable_key)
        write_parquet(dim_review_source, GOLD_DIR / "dim_review_source.parquet")
        reviews["review_source_key"] = reviews["source_platform"].apply(_stable_key)

        fact_columns = [
            "review_id",
            "time_key",
            "product_id",
            "review_source_key",
            "review_text",
            "sentiment_score",
            "sentiment_label",
        ]
        fact_review = reviews[[column for column in fact_columns if column in reviews.columns]].copy()
        write_parquet(fact_review, GOLD_DIR / "fact_review.parquet")

    date_sources = []
    if not sales.empty and "order_date" in sales.columns:
        date_sources.append(sales["order_date"])
    if not reviews.empty and "created_at" in reviews.columns:
        date_sources.append(reviews["created_at"])
    if date_sources:
        dim_time = _build_dim_time(pd.concat(date_sources, ignore_index=True))
        write_parquet(dim_time, GOLD_DIR / "dim_time.parquet")

    generated = sorted(path.name for path in GOLD_DIR.glob("*.parquet"))
    print(f"Gold tables generated: {', '.join(generated) if generated else 'none'}")
