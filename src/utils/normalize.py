"""Query normalization: aliases, typos, multilingual hints."""

from __future__ import annotations

import re

from src.config import BRAND_ALIASES, REGION_ALIASES


def normalize_query(text: str) -> str:
    """Apply alias expansion and light typo correction."""
    q = text.strip()
    # Longest aliases first; word boundaries prevent corona -> coroNorth America (na alias).
    aliases = sorted(
        {**BRAND_ALIASES, **REGION_ALIASES}.items(),
        key=lambda x: len(x[0]),
        reverse=True,
    )
    for alias, canonical in aliases:
        pattern = re.compile(rf"\b{re.escape(alias)}\b", re.IGNORECASE)
        q = pattern.sub(canonical, q)
    # Common KPI typos
    replacements = {
        r"\brevnue\b": "revenue",
        r"\bmarkeitng\b": "marketing",
        r"\bdistrubution\b": "distribution",
        r"\bout of stock\b": "out_of_stock",
    }
    for pat, rep in replacements.items():
        q = re.sub(pat, rep, q, flags=re.IGNORECASE)
    return q


def detect_mixed_language(text: str) -> bool:
    """Heuristic: non-ASCII letters suggest mixed-language query."""
    return bool(re.search(r"[^\x00-\x7F]", text))
