"""FMCG Enterprise QNA Agent — configuration."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "documents"
OUTPUT_DIR = ROOT / "output"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL_ROUTER = os.getenv("OPENAI_MODEL_ROUTER", "gpt-4o-mini")
OPENAI_MODEL_SYNTHESIS = os.getenv("OPENAI_MODEL_SYNTHESIS", "gpt-4o-mini")
OPENAI_MODEL_SQL = os.getenv("OPENAI_MODEL_SQL", "gpt-4o-mini")

# Demo mode uses cached responses when no API key (notebook / offline eval).
DEMO_MODE = os.getenv("DEMO_MODE", "auto").lower()
if DEMO_MODE == "auto":
    DEMO_MODE = "1" if not OPENAI_API_KEY else "0"
DEMO_MODE = DEMO_MODE in ("1", "true", "yes")

DB_PATH = DATA_DIR / "fmcg_analytics.db"
ALLOWED_SQL_TABLES = frozenset(
    {"sales_performance", "marketing_campaigns", "distribution_metrics", "product_catalog"}
)
MAX_HISTORY_TURNS = int(os.getenv("MAX_HISTORY_TURNS", "12"))
MEMORY_SUMMARY_THRESHOLD = int(os.getenv("MEMORY_SUMMARY_THRESHOLD", "8"))

BRAND_ALIASES = {
    "bud": "Budweiser",
    "budwiser": "Budweiser",
    "corona extra": "Corona",
    "stella": "Stella Artois",
    "michelob": "Michelob Ultra",
    "becks": "Beck's",
    "mich ultra": "Michelob Ultra",
}

REGION_ALIASES = {
    "na": "North America",
    "north am": "North America",
    "europe": "EMEA",
    "latam": "LATAM",
    "asia": "APAC",
}
