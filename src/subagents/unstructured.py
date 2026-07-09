"""Unstructured document retrieval sub-agent."""

from __future__ import annotations

from src.subagents.structured import SubAgentResult
from src.tools.rag_engine import format_citations, get_rag


def run_unstructured_agent(question: str, entities: dict | None = None) -> SubAgentResult:
    entities = entities or {}
    tags = []
    for b in entities.get("brands", []):
        tags.append(b)
    for r in entities.get("regions", []):
        tags.append(r)
    rag = get_rag()
    chunks = rag.retrieve(question, top_k=3, tags=tags or None)
    if not chunks:
        return SubAgentResult(
            agent="unstructured",
            content="No relevant policy/strategy documents found for this query.",
            sources=[],
        )
    body = "\n\n---\n\n".join(f"**{c.title}**\n{c.text[:800]}" for c in chunks)
    cites = format_citations(chunks)
    content = f"**Document excerpts**\n\n{body}\n\n**Sources**\n{cites}"
    sources = [c.doc_id.split("#")[0] for c in chunks]
    return SubAgentResult(agent="unstructured", content=content, sources=sources)
