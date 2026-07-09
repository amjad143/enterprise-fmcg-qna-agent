"""Simulated internet search for industry context (demo-safe)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class WebResult:
    title: str
    snippet: str
    url: str


# Curated FMCG/beer industry snippets for reproducible demo
_CURATED = [
    WebResult(
        "Global beer market outlook 2024",
        "Premium and light beer segments continue to outpace standard lager in North America. "
        "Digital marketing ROI remains a focus for major brewers.",
        "https://example.com/beer-market-2024",
    ),
    WebResult(
        "LATAM beverage trends",
        "Corona and local premium brands see summer volume peaks in Mexico and Brazil.",
        "https://example.com/latam-beverage",
    ),
    WebResult(
        "Supply chain resilience FMCG",
        "Out-of-stock rates above 3% correlate with revenue leakage in distributed categories.",
        "https://example.com/fmcg-supply-chain",
    ),
]


def web_search(query: str, max_results: int = 3) -> list[WebResult]:
    """Demo web search — keyword match over curated snippets.

    In production, swap for Tavily/SerpAPI/Bing with caching and rate limits."""
    q = query.lower()
    scored = []
    for r in _CURATED:
        text = (r.title + " " + r.snippet).lower()
        score = sum(1 for w in q.split() if w in text)
        if score:
            scored.append((score, r))
    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored:
        return _CURATED[:max_results]
    return [r for _, r in scored[:max_results]]
