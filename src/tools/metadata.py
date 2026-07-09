"""Metadata discovery for KPIs, dimensions, datasets."""

from __future__ import annotations

import json
from pathlib import Path

from src.config import DATA_DIR
from src.tools.sql_engine import get_schema_metadata


def get_business_metadata() -> dict:
    hierarchy_path = DATA_DIR / "business_hierarchy.json"
    hierarchy = {}
    if hierarchy_path.exists():
        hierarchy = json.loads(hierarchy_path.read_text(encoding="utf-8"))
    schema = get_schema_metadata()
    return {
        "company": hierarchy.get("company", "AB InBev GCC"),
        "kpis": hierarchy.get("kpis", []),
        "dimensions": hierarchy.get("dimensions", []),
        "regions": list(hierarchy.get("regions", {}).keys()),
        "brands": hierarchy.get("regions", {}).get("North America", {}).get("brands_active", []),
        "tables": schema["tables"],
        "documents": [p.stem for p in (DATA_DIR.parent / "documents").glob("*.md")],
    }


def format_metadata_answer() -> str:
    meta = get_business_metadata()
    lines = [
        "**Available datasets (SQL tables)**",
        ", ".join(f"`{t}`" for t in meta["tables"]),
        "",
        "**KPIs**",
        ", ".join(f"`{k}`" for k in meta["kpis"]),
        "",
        "**Dimensions**",
        ", ".join(meta["dimensions"]),
        "",
        "**Brands**",
        ", ".join(meta["brands"]),
        "",
        "**Regions**",
        ", ".join(meta["regions"]),
        "",
        "**Policy / strategy documents**",
        ", ".join(meta["documents"]),
    ]
    return "\n".join(lines)
