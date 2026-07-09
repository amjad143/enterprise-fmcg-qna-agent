"""Response formatting helpers."""

from __future__ import annotations

import json
from typing import Any

import pandas as pd


def dataframe_to_markdown(df: pd.DataFrame, max_rows: int = 15) -> str:
    if df.empty:
        return "_No rows returned._"
    view = df.head(max_rows)
    headers = "| " + " | ".join(str(c) for c in view.columns) + " |"
    sep = "| " + " | ".join("---" for _ in view.columns) + " |"
    rows = []
    for _, row in view.iterrows():
        rows.append("| " + " | ".join(str(v) for v in row) + " |")
    note = ""
    if len(df) > max_rows:
        note = f"\n\n_Showing {max_rows} of {len(df)} rows._"
    return "\n".join([headers, sep, *rows]) + note


def format_units(kpi: str, value: Any) -> str:
    if value is None:
        return "N/A"
    if "usd_m" in kpi:
        return f"${value}M"
    if "pct" in kpi or kpi.endswith("_pct"):
        return f"{value}%"
    if kpi == "volume_hl":
        return f"{value:,} HL"
    if kpi == "impressions_m":
        return f"{value}M impressions"
    return str(value)


def append_limitations(answer: str, limitations: list[str]) -> str:
    if not limitations:
        return answer
    block = "\n\n**Assumptions & limitations**\n" + "\n".join(f"- {x}" for x in limitations)
    return answer + block
