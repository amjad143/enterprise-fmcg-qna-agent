"""Metadata discovery sub-agent."""

from __future__ import annotations

from src.subagents.structured import SubAgentResult
from src.tools.metadata import format_metadata_answer


def run_metadata_agent(question: str, entities: dict | None = None) -> SubAgentResult:
    return SubAgentResult(
        agent="metadata",
        content=format_metadata_answer(),
        sources=["business_hierarchy.json", "schema"],
    )
