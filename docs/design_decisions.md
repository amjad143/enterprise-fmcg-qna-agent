# Design Decisions

## 1. Orchestrator pattern vs full LangGraph

**Decision:** Lightweight Python orchestrator with explicit intent routing, with LangGraph-ready seams.

**Why:** Assessment deadline favors a runnable, documented prototype. The flow mirrors **ReAct** (route → tool → synthesize) without heavy graph boilerplate. Production path: migrate `FMCGQnAOrchestrator.handle()` nodes to LangGraph for parallel tool calls and checkpointing.

## 2. SQLite for structured data

**Decision:** Ship CSV + SQLite generated from the same synthetic FMCG datasets.

**Why:** Zero external DB setup for reviewers; SQL safety rules are easy to enforce. Enterprise scale would use BigQuery/Snowflake with the same NL→SQL layer and row-level security.

## 3. Simple TF-IDF RAG vs vector DB

**Decision:** Paragraph-chunk index with token overlap scoring.

**Why:** Reproducible offline demos; no embedding API cost for evaluators. Trade-off: weaker semantic recall vs OpenAI/Cohere embeddings + Chroma. Documented upgrade path in `agent_internals.md`.

## 4. Intent validation before retrieval

**Decision:** Rule-based classifier first; optional LLM refine when API key present.

**Why:** Prevents expensive/wrong SQL on ambiguous queries; supports **clarification** UX. Rules cover greetings, OOS, metadata, hybrid, and coding routes reliably in tests.

## 5. Demo mode default

**Decision:** `DEMO_MODE=1` when no `OPENAI_API_KEY`.

**Why:** Notebook and GitHub reviewers can run end-to-end without secrets. Live mode enables GPT synthesis for higher answer quality.

## 6. Hybrid answers

**Decision:** `HYBRID` intent runs both structured + unstructured sub-agents.

**Why:** Assessment explicitly requires hybrid retrieval across overlapping entities (numbers + policy narrative).

## 7. Hierarchy-aware fallback

**Decision:** Metadata endpoint + SQL schema hints list regions, brands, KPIs; unsupported granularities return transparent limitations block.

**Why:** Matches requirement for graceful degradation and metadata discovery.

## 8. Answer validation + retry

**Decision:** Heuristic validator (length, numeric presence, citations); one structured retry if score &lt; 0.6.

**Why:** Reduces empty/garbled answers without LLM-as-judge cost on every turn. Production: add LLM judge on sample traffic.

## 9. Memory compression

**Decision:** After N turns, summarize older user topics into a system preamble; keep recent turns verbatim.

**Why:** Long interview-style sessions without unbounded context cost.

## 10. Web search stub

**Decision:** Curated FMCG/beer snippets with keyword ranking.

**Why:** Stable notebook outputs. Production: Tavily/Bing + cache TTL + source attribution.
