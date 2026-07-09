"""Internet search sub-agent."""

from __future__ import annotations

from src.subagents.structured import SubAgentResult
from src.tools.web_search import web_search


def run_web_agent(question: str, entities: dict | None = None) -> SubAgentResult:
    results = web_search(question)
    lines = []
    sources = []
    for r in results:
        lines.append(f"**{r.title}**\n{r.snippet}\n_{r.url}_")
        sources.append(r.url)
    content = "**External context (demo curated search)**\n\n" + "\n\n".join(lines)
    content += (
        "\n\n_Note: Production deployment would use a live search API with caching "
        "and source verification._"
    )
    return SubAgentResult(agent="web_search", content=content, sources=sources)
