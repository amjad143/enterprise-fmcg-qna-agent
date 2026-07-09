# Agent Internals

## File map

```
fmcg_qna_agent/
├── app.py                 # FastAPI /chat endpoint
├── cli.py                 # Interactive terminal
├── src/
│   ├── agent/orchestrator.py   # Main agent loop
│   ├── subagents/              # structured, unstructured, web, coding, metadata
│   ├── tools/                    # sql_engine, rag_engine, web_search, metadata
│   └── utils/                    # intent, memory, validation, normalize, formatting
├── data/                  # CSV + SQLite (generated)
├── documents/             # Markdown knowledge base
├── scripts/generate_data.py
└── notebooks/sample_qa_demo.ipynb
```

## Intent router (`src/utils/intent.py`)

Enumerates intents required by the assessment:

- `GREETING`, `CAPABILITIES`, `OUT_OF_SCOPE`
- `CLARIFICATION_NEEDED` — blocks retrieval until user specifies brand/region
- `STRUCTURED`, `UNSTRUCTURED`, `HYBRID`
- `WEB_SEARCH`, `CODING`, `METADATA`, `COMPARISON`, `TEMPORAL`

Entity extraction captures brands, regions, quarters, and mixed-language flag.

## Structured sub-agent (`src/subagents/structured.py`)

1. `nl_to_sql()` — rule templates for common KPI questions; LLM fallback in live mode.
2. `_validate_sql()` — rejects non-SELECT and non-allowlisted tables.
3. `execute_sql()` — pandas → markdown table for synthesis.

## Unstructured sub-agent (`src/subagents/unstructured.py`)

1. Loads markdown docs with **entity tags** in header metadata.
2. Chunks by paragraph (~500 chars).
3. Scores by token overlap + tag bonus.
4. Returns excerpts + citation list (`doc_id`).

Filtering hooks: `tags`, `recency_hint` (string match in body).

## Orchestrator synthesis (`src/agent/orchestrator.py`)

```python
for sub_agent in intent.sub_agents:
    sub_results.append(run_*_agent(...))
answer = _synthesize(question, sub_results, history)
validation = validate_answer(...)
if validation.retry_recommended:
    # one structured retry
```

Appends **Assumptions & limitations** when sub-agents error or return empty.

## Conversation memory (`src/utils/memory.py`)

- Stores alternating user/assistant turns.
- When length exceeds `MAX_HISTORY_TURNS`, compresses older turns into `summary` string.
- `as_messages()` feeds synthesis prompt.

## Extension hooks

1. **LangGraph:** each sub-agent = tool node; orchestrator = conditional edges on `Intent`.
2. **Embeddings:** replace `SimpleRAG._score` with Chroma + `text-embedding-3-small`.
3. **Live web:** implement `web_search()` via Tavily with Redis cache.
4. **NL2SQL:** add EXPLAIN validation + row limits + query cost score.

## Assessment attribute coverage

| Attribute | Implementation |
|-----------|----------------|
| Single/multi-turn | `ConversationMemory` + session_id in API |
| Greeting / capabilities / OOS | Intent enum + canned responses |
| Intent validation | `classify_intent` before sub-agents |
| Clarification | `CLARIFICATION_NEEDED` + question text |
| Aliases / typos | `normalize_query` |
| Multilingual | `detect_mixed_language` flag |
| SQL safety | allowlist + forbidden keywords |
| Document citations | RAG sub-agent source list |
| Hybrid retrieval | `HYBRID` runs structured + unstructured |
| Validation / retry | `validation.py` + orchestrator retry |
| Markdown tables | `dataframe_to_markdown` |
| Temporal / comparison | intent types + SQL ordering |
| Follow-up suggestions | `_follow_ups()` |
| Memory optimization | `_compress()` |
| Metadata queries | metadata sub-agent |
| Hierarchy fallback | limitations block + metadata API |
| Transparent limitations | `append_limitations` |
