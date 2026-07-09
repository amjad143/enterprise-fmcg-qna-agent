# FMCG Enterprise QNA Agent — Architecture

## Overview

This prototype implements an **enterprise Insights Copilot** for an FMCG (beer) company context, aligned with the AB InBev GCC assessment brief. A **main orchestrator** validates intent, delegates to **specialized sub-agents**, and **synthesizes** a single user-facing answer.

```
User → FastAPI / CLI
         ↓
   Intent Router (validate before retrieval)
         ↓
   ┌─────┴─────┬─────────────┬──────────┬─────────┐
   │ Structured│ Unstructured│ Web      │ Coding  │
   │ (SQL)     │ (RAG docs)  │ Search   │ (pandas)│
   └─────┬─────┴─────────────┴──────────┴─────────┘
         ↓
   Synthesizer (LLM or rule-based in demo mode)
         ↓
   Validator + follow-up suggestions
```

## Sub-agents

| Sub-agent | Responsibility | Data source |
|-----------|----------------|-------------|
| **structured** | NL→SQL, safe SELECT execution | SQLite `fmcg_analytics.db` |
| **unstructured** | Policy/strategy retrieval + citations | Markdown docs in `documents/` |
| **web_search** | External industry context | Curated snippets (swap for live API) |
| **coding** | Pandas analytics on CSVs | `data/*.csv` |
| **metadata** | KPI/table/document discovery | `business_hierarchy.json` + schema |

## Conversation flow

1. **Normalize** query (aliases: `bud` → Budweiser, `NA` → North America; typo fixes).
2. **Classify intent** — greeting, capabilities, out-of-scope, clarification, structured, unstructured, hybrid, etc.
3. **Block retrieval** if clarification required (missing brand/region for narrow SQL).
4. **Invoke sub-agents** (sequential in prototype; production: parallel tool calls).
5. **Synthesize** markdown answer with units and citations.
6. **Validate** quality; optional single retry.
7. **Update memory** with compression for long sessions.

## Overlapping entities (assessment requirement)

Synthetic datasets and documents share:

- **Brands:** Budweiser, Corona, Stella Artois, Michelob Ultra, Beck's
- **Regions:** North America, EMEA, LATAM, APAC
- **Quarters:** Q1 2024 … Q1 2025
- **KPIs:** revenue_usd_m, volume_hl, roi_pct, distribution_pct, out_of_stock_pct, etc.

This enables **hybrid retrieval** — e.g. Corona ROI in LATAM from SQL plus narrative from the Corona Marketing Playbook.

## Security

- SQL: **read-only** SELECT, table allowlist, forbidden DDL/DML keywords.
- Coding: sandboxed `exec` with empty builtins (demo only; production uses isolated workers).

## Deployment

- **API:** `uvicorn app:app --reload`
- **CLI:** `python cli.py`
- **Demo mode:** `DEMO_MODE=1` — no OpenAI key; uses rule-based synthesis + cached samples.

See also: `design_decisions.md`, `cost_latency_tradeoffs.md`, `agent_internals.md`.
