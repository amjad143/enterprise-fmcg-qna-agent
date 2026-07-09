"""Generate overlapping FMCG datasets for the enterprise QNA agent prototype."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

BRANDS = ["Budweiser", "Corona", "Stella Artois", "Michelob Ultra", "Beck's"]
REGIONS = ["North America", "EMEA", "LATAM", "APAC"]
COUNTRIES = {
    "North America": ["USA", "Canada", "Mexico"],
    "EMEA": ["UK", "Germany", "Belgium"],
    "LATAM": ["Brazil", "Colombia", "Argentina"],
    "APAC": ["China", "Japan", "India"],
}
QUARTERS = ["Q1 2024", "Q2 2024", "Q3 2024", "Q4 2024", "Q1 2025"]


def build_sales() -> pd.DataFrame:
    rows = []
    for brand in BRANDS:
        for region in REGIONS:
            for quarter in QUARTERS:
                base = hash((brand, region, quarter)) % 5000 + 8000
                rows.append(
                    {
                        "brand": brand,
                        "region": region,
                        "quarter": quarter,
                        "revenue_usd_m": round(base * 0.12, 2),
                        "volume_hl": int(base * 3.4),
                        "market_share_pct": round(8 + (hash(brand) % 12) * 0.3, 2),
                    }
                )
    return pd.DataFrame(rows)


def build_marketing() -> pd.DataFrame:
    rows = []
    for brand in BRANDS:
        for region in REGIONS:
            for quarter in QUARTERS:
                spend = 1.2 + (hash((brand, region)) % 80) / 10
                rows.append(
                    {
                        "brand": brand,
                        "region": region,
                        "quarter": quarter,
                        "spend_usd_m": round(spend, 2),
                        "impressions_m": int(spend * 42),
                        "roi_pct": round(110 + (hash(quarter + brand) % 40), 2),
                        "channel": ["TV", "Digital", "OOH"][hash(brand) % 3],
                    }
                )
    return pd.DataFrame(rows)


def build_distribution() -> pd.DataFrame:
    rows = []
    for brand in BRANDS:
        for region, countries in COUNTRIES.items():
            for country in countries:
                for quarter in QUARTERS:
                    rows.append(
                        {
                            "brand": brand,
                            "region": region,
                            "country": country,
                            "quarter": quarter,
                            "distribution_pct": round(72 + (hash(country + brand) % 25), 1),
                            "out_of_stock_pct": round(1 + (hash(quarter) % 8) * 0.4, 2),
                        }
                    )
    return pd.DataFrame(rows)


def build_products() -> pd.DataFrame:
    rows = []
    for brand in BRANDS:
        for i in range(3):
            rows.append(
                {
                    "brand": brand,
                    "sku": f"{brand[:3].upper()}-{100 + i}",
                    "category": ["Lager", "Premium Lager", "Light Beer"][i % 3],
                    "abv_pct": round(4.2 + i * 0.4, 1),
                    "pack_size": ["330ml", "500ml", "12-pack"][i % 3],
                    "launch_year": 2018 + i,
                }
            )
    return pd.DataFrame(rows)


def build_hierarchy() -> dict:
    return {
        "company": "AB InBev GCC",
        "regions": {
            r: {"countries": COUNTRIES[r], "brands_active": BRANDS}
            for r in REGIONS
        },
        "kpis": [
            "revenue_usd_m",
            "volume_hl",
            "market_share_pct",
            "spend_usd_m",
            "roi_pct",
            "distribution_pct",
            "out_of_stock_pct",
        ],
        "dimensions": ["brand", "region", "country", "quarter", "channel", "category"],
    }


def load_sqlite() -> None:
    db_path = DATA_DIR / "fmcg_analytics.db"
    conn = sqlite3.connect(db_path)
    build_sales().to_sql("sales_performance", conn, if_exists="replace", index=False)
    build_marketing().to_sql("marketing_campaigns", conn, if_exists="replace", index=False)
    build_distribution().to_sql("distribution_metrics", conn, if_exists="replace", index=False)
    build_products().to_sql("product_catalog", conn, if_exists="replace", index=False)
    conn.close()


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    build_sales().to_csv(DATA_DIR / "sales_performance.csv", index=False)
    build_marketing().to_csv(DATA_DIR / "marketing_campaigns.csv", index=False)
    build_distribution().to_csv(DATA_DIR / "distribution_metrics.csv", index=False)
    build_products().to_csv(DATA_DIR / "product_catalog.csv", index=False)
    (DATA_DIR / "business_hierarchy.json").write_text(
        json.dumps(build_hierarchy(), indent=2), encoding="utf-8"
    )
    load_sqlite()
    print(f"Generated datasets in {DATA_DIR}")


if __name__ == "__main__":
    main()
