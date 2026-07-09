# FMCG Enterprise QNA Agent (AB InBev GCC Assessment)

Enterprise-level **multi-agent Q&A prototype** for an FMCG (beer) analytics copilot. Built for the AI Engineer assessment: overlapping synthetic datasets + policy documents, sub-agents for structured/unstructured/web/coding retrieval, and a synthesizing orchestrator.

## Features

- **Main orchestrator** routes intent and merges sub-agent outputs
- **Sub-agents:** SQL analytics, document RAG (citations), web search (demo), pandas coding, metadata discovery
- **Conversation:** multi-turn memory, greetings, capabilities, out-of-scope, clarification
- **Safety:** read-only SQL allowlist, answer validation + retry
- **Demo mode:** runs without API keys (notebook-friendly)

## Quick start

```bash
cd fmcg_qna_agent
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
cp .env.example .env            # DEMO_MODE=1 by default

python scripts/generate_data.py
python scripts/build_notebook.py
python scripts/run_and_save_outputs.py   # writes output/ with JSON + markdown responses

# CLI
python cli.py

# API
uvicorn app:app --reload
# POST http://localhost:8000/chat  {"message": "What KPIs are available?"}
```

## Project structure

| Path | Description |
|------|-------------|
| `data/` | CSV + SQLite (`sales_performance`, `marketing_campaigns`, …) |
| `documents/` | Brand/policy markdown with overlapping entity tags |
| `src/agent/orchestrator.py` | Main agent |
| `src/subagents/` | Structured, unstructured, web, coding, metadata |
| `docs/` | Architecture, design decisions, cost/latency, internals |
| `notebooks/sample_qa_demo.ipynb` | **Prerun** sample questions & answers |
| `cache/demo_responses.json` | Offline answer cache |

## Sample questions

1. What was **Budweiser revenue** in **North America** for **Q2 2024**?
2. Compare **Corona ROI** vs spend in **LATAM**
3. What does the **supply chain policy** say about **out of stock** thresholds?
4. What **KPIs and tables** are available?
5. Run **python** to calculate top brands by revenue

## Documentation

- [Architecture](docs/architecture.md)
- [Design decisions](docs/design_decisions.md)
- [Cost, latency & model trade-offs](docs/cost_latency_tradeoffs.md)
- [Agent internals](docs/agent_internals.md)

## Live LLM mode

Set in `.env`:

```
OPENAI_API_KEY=sk-...
DEMO_MODE=0
```

Uses `gpt-4o-mini` for optional intent refine, NL→SQL fallback, and answer synthesis.

## GitHub submission

1. Create a new GitHub repository
2. Push this `fmcg_qna_agent` folder (or entire repo root)
3. Share the link in your reply email

```bash
git init
git add .
git commit -m "FMCG enterprise QNA multi-agent assessment submission"
git remote add origin https://github.com/<you>/fmcg-qna-agent.git
git push -u origin main
```

## Author

Amjad Khan Pathan — AI Engineer assessment submission
