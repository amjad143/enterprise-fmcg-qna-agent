# Cost, Latency, and Model Usage Trade-offs

## Model routing strategy

| Stage | Model (live mode) | Purpose | Cost driver |
|-------|-------------------|---------|-------------|
| Intent refine (optional) | `gpt-4o-mini` | Disambiguate edge intents | 1 small call / query |
| NL→SQL (fallback) | `gpt-4o-mini` | Complex SQL when rules fail | 1 call when needed |
| Synthesis | `gpt-4o-mini` | Final markdown answer | ~900 output tokens |
| **Demo mode** | None | Rule merge of sub-agent outputs | **$0** |

**Trade-off:** `gpt-4o-mini` balances cost (~$0.15–0.60 / 1M tokens) vs quality. Technical/comparison questions could route to `gpt-4o` (+quality, +3–5x cost).

## Latency budget (typical)

| Path | Demo mode | Live mode (est.) |
|------|-----------|------------------|
| Greeting / metadata | &lt;5 ms | &lt;5 ms |
| Structured only | 10–30 ms | 800–2000 ms (with synthesis) |
| Hybrid (SQL + RAG) | 20–50 ms | 1.5–3.5 s |
| Coding (pandas) | 50–200 ms | + synthesis |

**Optimizations for production:**

1. **Parallel sub-agent calls** — cut hybrid latency ~40%.
2. **Semantic cache** — repeat KPI questions (&lt;50 ms cache hit).
3. **Rule-first SQL** — skip LLM SQL for 70%+ of analytic questions.
4. **Streaming synthesis** — improve perceived latency (TTFT ~400 ms).

## Cost controls

- Default demo mode for CI/notebook (zero API spend).
- Cap `max_tokens` on synthesis (900).
- Memory compression reduces prompt size on turn 10+.
- SQL allowlist prevents runaway scans (add `LIMIT` in generator).

## When to use which sub-agent

| User need | Sub-agent | Avoid |
|-----------|-----------|-------|
| Revenue, ROI, distribution numbers | structured | unstructured only |
| Policy thresholds, strategy narrative | unstructured | SQL alone |
| Industry/news context | web_search | hallucinating without sources |
| Custom aggregates | coding | manual SQL for one-offs |
| "What data exists?" | metadata | full RAG |

## Quality vs cost

| Approach | Quality | Cost |
|----------|---------|------|
| Demo rule synthesis | Medium (deterministic) | Free |
| gpt-4o-mini synthesis | High for most KPI Q&A | Low |
| gpt-4o synthesis | Best for multi-hop reasoning | Medium |
| LLM-as-judge validation | Best QA metrics | +1 call/answer |

**Recommendation for pilot:** gpt-4o-mini synthesis + heuristic validation; sample 5% traffic with LLM judge for offline eval.
