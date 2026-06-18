from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from etl.utils.settings import GOLD_DIR, RAW_JSON_DIR, SOURCE_EXCEL_DIR, ensure_directories


RANDOM_SEED = 42


def _load_products() -> pd.DataFrame:
    product_path = GOLD_DIR / "dim_product.parquet"
    if not product_path.exists():
        raise FileNotFoundError(
            "lake/gold/dim_product.parquet belum ada. Jalankan pipeline PostgreSQL dulu sebelum membuat sample source."
        )

    products = pd.read_parquet(product_path)
    products = products[["product_id", "product_name", "list_price"]].copy()
    products["list_price"] = pd.to_numeric(products["list_price"], errors="coerce").fillna(0)
    products = products[products["list_price"] > 0]
    if products.empty:
        raise ValueError("Tidak ada produk dengan list_price > 0 untuk sample data.")
    return products.reset_index(drop=True)


def _random_date(start: date, end: date) -> date:
    delta_days = (end - start).days
    return start + timedelta(days=random.randint(0, delta_days))


def generate_offline_sales(products: pd.DataFrame, row_count: int = 120) -> Path:
    salespeople = ["Andi Pratama", "Siti Rahma", "Bima Saputra", "Nadia Putri", "Raka Wibowo"]
    customers = [
        (91001, "Toko Sepeda Surabaya"),
        (91002, "Komunitas Gowes ITS"),
        (91003, "Bike Center Sidoarjo"),
        (91004, "Urban Cycle Malang"),
        (91005, "Surabaya Cycling Club"),
    ]

    rows = []
    for index in range(1, row_count + 1):
        product = products.sample(1, random_state=random.randint(1, 999_999)).iloc[0]
        customer_id, customer_name = random.choice(customers)
        order_qty = random.randint(1, 5)
        unit_price = round(float(product["list_price"]) * random.uniform(0.92, 1.05), 2)
        rows.append(
            {
                "sales_id": f"OFF-{index:04d}",
                "sales_order_id": f"SO-OFF-{index:04d}",
                "order_date": _random_date(date(2022, 6, 1), date(2024, 6, 30)).isoformat(),
                "product_id": int(product["product_id"]),
                "product_name": product["product_name"],
                "customer_id": customer_id,
                "customer_name": customer_name,
                "salesperson": random.choice(salespeople),
                "order_qty": order_qty,
                "unit_price": unit_price,
                "line_total": round(order_qty * unit_price, 2),
                "sales_channel": "Store/Salesperson",
                "is_simulated": True,
            }
        )

    output_path = SOURCE_EXCEL_DIR / "offline_sales_simulated.xlsx"
    pd.DataFrame(rows).to_excel(output_path, index=False)
    return output_path


def generate_reviews(products: pd.DataFrame, row_count: int = 160) -> list[Path]:
    positive_templates = [
        "I love the {product}. The build quality feels strong and reliable.",
        "The {product} is comfortable for daily rides. Great value.",
        "Very satisfied with the {product}. It performs better than expected.",
    ]
    neutral_templates = [
        "The {product} works as expected, nothing special but acceptable.",
        "I tried the {product}. It is okay for regular use.",
        "The {product} has average quality for its price range.",
    ]
    negative_templates = [
        "The {product} needs improvement. The component feels less durable.",
        "Not fully satisfied with the {product}. The ride experience could be better.",
        "The {product} has quality issues after several uses.",
    ]
    template_groups = [
        ("Positive", positive_templates),
        ("Neutral", neutral_templates),
        ("Negative", negative_templates),
    ]

    rows_by_date: dict[str, list[dict]] = {}
    for index in range(1, row_count + 1):
        product = products.sample(1, random_state=random.randint(1, 999_999)).iloc[0]
        expected_sentiment, templates = random.choices(
            template_groups,
            weights=[0.52, 0.28, 0.20],
            k=1,
        )[0]
        created_date = _random_date(date(2025, 6, 1), date(2025, 6, 14)).isoformat()
        review_text = random.choice(templates).format(product=product["product_name"])
        rows_by_date.setdefault(created_date, []).append(
            {
                "review_id": f"SIM-TW-{index:04d}",
                "created_at": created_date,
                "product_id": int(product["product_id"]),
                "product_name": product["product_name"],
                "username": f"sim_user_{index:04d}",
                "review_text": review_text,
                "source_platform": "Twitter/X",
                "source_api": "REST API Marketplace Simulated",
                "expected_sentiment": expected_sentiment,
                "is_simulated": True,
            }
        )

    output_paths = []
    for created_date, rows in sorted(rows_by_date.items()):
        output_path = RAW_JSON_DIR / f"twitter_reviews_{created_date}.json"
        payload = {
            "source": "REST API Marketplace Simulated",
            "platform": "Twitter/X",
            "fetched_at": f"{created_date}T23:59:00",
            "data": rows,
        }
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)
        output_paths.append(output_path)
    return output_paths


def main() -> None:
    random.seed(RANDOM_SEED)
    ensure_directories()
    products = _load_products()
    review_paths = generate_reviews(products)
    print(f"Created {len(review_paths)} simulated REST API Marketplace JSON files in {RAW_JSON_DIR}")
    print("Catatan: data review ini simulasi untuk kebutuhan project, bukan hasil crawling/API asli.")
    print("Offline sales sekarang diambil dari PostgreSQL OLTP berdasarkan kolom salespersonid.")


if __name__ == "__main__":
    main()
