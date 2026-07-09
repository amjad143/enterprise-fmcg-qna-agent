"""Coding / analytics sub-agent — safe pandas on local CSVs."""

from __future__ import annotations

import io
from contextlib import redirect_stdout

import pandas as pd

from src.config import DATA_DIR
from src.subagents.structured import SubAgentResult


def run_coding_agent(question: str, entities: dict | None = None) -> SubAgentResult:
    """Execute a bounded analytics script over FMCG CSVs."""
    sales = DATA_DIR / "sales_performance.csv"
    marketing = DATA_DIR / "marketing_campaigns.csv"
    if not sales.exists():
        return SubAgentResult(
            agent="coding",
            content="Data files missing. Run `python scripts/generate_data.py`.",
            sources=[],
            error="missing_data",
        )

    code = f"""
import pandas as pd
sales = pd.read_csv(r'{sales}')
mkt = pd.read_csv(r'{marketing}')
merged = sales.merge(mkt, on=['brand','region','quarter'], how='inner')
by_brand = merged.groupby('brand').agg(
    revenue_usd_m=('revenue_usd_m','sum'),
    spend_usd_m=('spend_usd_m','sum'),
    avg_roi=('roi_pct','mean')
).round(2).sort_values('revenue_usd_m', ascending=False)
print('Top brands by revenue with marketing efficiency:')
print(by_brand.to_string())
"""
    buf = io.StringIO()
    local_vars: dict = {"pd": pd}
    try:
        with redirect_stdout(buf):
            exec(code, {"__builtins__": {}}, local_vars)  # noqa: S102 — sandboxed demo
        output = buf.getvalue()
        content = f"**Analytics output (pandas)**\n\n```\n{output.strip()}\n```"
        return SubAgentResult(
            agent="coding",
            content=content,
            sources=["sales_performance.csv", "marketing_campaigns.csv"],
        )
    except Exception as e:
        return SubAgentResult(
            agent="coding", content=f"Coding agent error: {e}", sources=[], error=str(e)
        )
