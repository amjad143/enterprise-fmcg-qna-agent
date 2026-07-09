"""Safe read-only SQL execution for structured FMCG data."""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.config import ALLOWED_SQL_TABLES, DB_PATH, DEMO_MODE, OPENAI_API_KEY, OPENAI_MODEL_SQL


@dataclass
class SQLResult:
    sql: str
    dataframe: pd.DataFrame
    error: str = ""


FORBIDDEN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|ATTACH|PRAGMA|TRUNCATE|GRANT|EXEC)\b",
    re.I,
)


def _validate_sql(sql: str) -> str | None:
    if FORBIDDEN.search(sql):
        return "Only SELECT queries are permitted."
    tables = re.findall(r"\bFROM\s+(\w+)|\bJOIN\s+(\w+)", sql, re.I)
    used = {t for pair in tables for t in pair if t}
    bad = used - ALLOWED_SQL_TABLES
    if bad:
        return f"Table(s) not allowed: {bad}. Allowed: {sorted(ALLOWED_SQL_TABLES)}"
    if not re.match(r"^\s*SELECT\b", sql, re.I):
        return "Query must start with SELECT."
    return None


def execute_sql(sql: str) -> SQLResult:
    err = _validate_sql(sql)
    if err:
        return SQLResult(sql=sql, dataframe=pd.DataFrame(), error=err)
    if not DB_PATH.exists():
        return SQLResult(sql=sql, dataframe=pd.DataFrame(), error="Database not found. Run scripts/generate_data.py")
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query(sql, conn)
        return SQLResult(sql=sql, dataframe=df)
    except Exception as e:
        return SQLResult(sql=sql, dataframe=pd.DataFrame(), error=str(e))
    finally:
        conn.close()


SCHEMA_HINT = """
Tables:
- sales_performance(brand, region, quarter, revenue_usd_m, volume_hl, market_share_pct)
- marketing_campaigns(brand, region, quarter, spend_usd_m, impressions_m, roi_pct, channel)
- distribution_metrics(brand, region, country, quarter, distribution_pct, out_of_stock_pct)
- product_catalog(brand, sku, category, abv_pct, pack_size, launch_year)
Quarters like 'Q2 2024'. Brands: Budweiser, Corona, Stella Artois, Michelob Ultra, Beck's.
"""


def _sql_literal(value: str) -> str:
    return value.replace("'", "''")


def nl_to_sql(question: str, entities: dict | None = None) -> str:
    """Generate SQL from natural language with safety validation."""
    entities = entities or {}
    q_lower = question.lower()

    brand = (entities.get("brands") or [None])[0]
    region = (entities.get("regions") or [None])[0]
    country = (entities.get("countries") or [None])[0]
    quarter = entities.get("quarter")

    if brand and ("roi" in q_lower or "marketing" in q_lower or "spend" in q_lower):
        where = [f"brand = '{_sql_literal(brand)}'"]
        if region:
            where.append(f"region = '{_sql_literal(region)}'")
        return (
            "SELECT brand, region, quarter, spend_usd_m, impressions_m, roi_pct, channel "
            f"FROM marketing_campaigns WHERE {' AND '.join(where)} ORDER BY quarter"
        )
    if brand and "revenue" in q_lower:
        where = [f"brand = '{_sql_literal(brand)}'"]
        if region:
            where.append(f"region = '{_sql_literal(region)}'")
        if quarter:
            where.append(f"quarter = '{_sql_literal(quarter)}'")
        if re.search(r"change|from q4 2024 to q1 2025", q_lower):
            where.append("quarter IN ('Q4 2024', 'Q1 2025')")
        return (
            "SELECT brand, region, quarter, revenue_usd_m, volume_hl, market_share_pct "
            f"FROM sales_performance WHERE {' AND '.join(where)} ORDER BY quarter"
        )
    if brand and "distribution" in q_lower:
        where = [f"brand = '{_sql_literal(brand)}'"]
        if region:
            where.append(f"region = '{_sql_literal(region)}'")
        if country:
            where.append(f"country = '{_sql_literal(country)}'")
        if quarter:
            where.append(f"quarter = '{_sql_literal(quarter)}'")
        return (
            "SELECT brand, region, country, quarter, distribution_pct, out_of_stock_pct "
            f"FROM distribution_metrics WHERE {' AND '.join(where)} ORDER BY quarter LIMIT 20"
        )
    if "compare" in q_lower and brand:
        if "roi" in q_lower or "marketing" in q_lower or "spend" in q_lower:
            where = [f"brand = '{_sql_literal(brand)}'"]
            if region:
                where.append(f"region = '{_sql_literal(region)}'")
            return (
                "SELECT brand, region, quarter, spend_usd_m, roi_pct "
                f"FROM marketing_campaigns WHERE {' AND '.join(where)} ORDER BY quarter"
            )
        where = [f"brand = '{_sql_literal(brand)}'"]
        if region:
            where.append(f"region = '{_sql_literal(region)}'")
        return (
            "SELECT brand, region, quarter, revenue_usd_m, volume_hl "
            f"FROM sales_performance WHERE {' AND '.join(where)} ORDER BY quarter"
        )

    if DEMO_MODE or not OPENAI_API_KEY:
        return (
            "SELECT brand, region, quarter, revenue_usd_m, volume_hl "
            "FROM sales_performance ORDER BY revenue_usd_m DESC LIMIT 10"
        )

    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_API_KEY)
    resp = client.chat.completions.create(
        model=OPENAI_MODEL_SQL,
        messages=[
            {
                "role": "system",
                "content": "You write SQLite SELECT only. No mutations. Return SQL only." + SCHEMA_HINT,
            },
            {"role": "user", "content": question},
        ],
        temperature=0,
        max_tokens=300,
    )
    sql = (resp.choices[0].message.content or "").strip()
    sql = re.sub(r"^```sql|```$", "", sql, flags=re.I).strip()
    return sql


def get_schema_metadata() -> dict:
    return {
        "tables": sorted(ALLOWED_SQL_TABLES),
        "schema_hint": SCHEMA_HINT.strip(),
        "db_path": str(DB_PATH),
    }
