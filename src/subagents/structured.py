"""Structured data retrieval sub-agent."""

from __future__ import annotations

from dataclasses import dataclass

from src.tools.sql_engine import execute_sql, nl_to_sql
from src.utils.formatting import dataframe_to_markdown


@dataclass
class SubAgentResult:
    agent: str
    content: str
    sources: list[str]
    raw_sql: str = ""
    error: str = ""


def run_structured_agent(question: str, entities: dict | None = None) -> SubAgentResult:
    sql = nl_to_sql(question, entities)
    result = execute_sql(sql)
    if result.error:
        return SubAgentResult(
            agent="structured",
            content=f"SQL validation/execution error: {result.error}",
            sources=["sales_performance", "marketing_campaigns", "distribution_metrics"],
            raw_sql=sql,
            error=result.error,
        )
    table = dataframe_to_markdown(result.dataframe)
    content = f"**Structured data result**\n\n```sql\n{sql}\n```\n\n{table}"
    return SubAgentResult(
        agent="structured",
        content=content,
        sources=list(result.dataframe.columns.astype(str))[:3] or ["sqlite"],
        raw_sql=sql,
    )
