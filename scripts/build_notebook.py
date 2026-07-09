#!/usr/bin/env python3
"""Build notebook with prerun Q&A sample outputs."""

from __future__ import annotations

import json
import os
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DEMO_MODE", "1")

from src.agent.orchestrator import FMCGQnAOrchestrator  # noqa: E402
from src.utils.memory import ConversationMemory  # noqa: E402

QUESTIONS = [
    "Hello",
    "What can you do?",
    "What KPIs and datasets are available?",
    "What was Budweiser revenue in North America for Q2 2024?",
    "Compare Corona marketing ROI vs spend in LATAM across quarters",
    "According to the supply chain policy, what triggers an escalation for out of stock?",
    "What does the Corona marketing playbook say about summer campaigns?",
    "What are latest industry trends for premium beer? (web)",
    "Run python to calculate top brands by revenue and marketing efficiency",
    "How did Stella Artois revenue in EMEA change from Q4 2024 to Q1 2025?",
]


def md_cell(source: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": source.splitlines(keepends=True)}


def code_cell(source: str) -> dict:
    return {
        "cell_type": "code",
        "metadata": {},
        "source": source.splitlines(keepends=True),
        "outputs": [],
        "execution_count": None,
    }


def main() -> None:
    orch = FMCGQnAOrchestrator()
    mem = ConversationMemory(session_id=str(uuid.uuid4()))
    results = []
    for q in QUESTIONS:
        mem.add("user", q)
        r = orch.handle(q, mem)
        mem.add("assistant", r.answer)
        results.append(
            {
                "question": q,
                "intent": r.intent,
                "sub_agents": r.sub_agents_used,
                "latency_ms": round(r.latency_ms, 1),
                "validation_score": r.validation_score,
                "answer": r.answer[:2500],
                "follow_ups": r.follow_up_suggestions,
            }
        )

    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
        "cells": [
            md_cell(
                "# FMCG Enterprise QNA Agent — Sample Q&A\n\n"
                "Prerun outputs from the multi-agent orchestrator (demo mode, no API key required).\n"
                "Repository: enterprise FMCG Insights Copilot prototype for AB InBev GCC assessment."
            ),
            code_cell(
                "import os, json\n"
                "os.environ['DEMO_MODE'] = '1'\n"
                "from src.agent.orchestrator import FMCGQnAOrchestrator\n"
                "from src.utils.memory import ConversationMemory\n"
                "import uuid\n\n"
                "orch = FMCGQnAOrchestrator()\n"
                "session = ConversationMemory(session_id=str(uuid.uuid4()))"
            ),
        ],
    }

    for item in results:
        nb["cells"].append(md_cell(f"## Question\n\n**{item['question']}**"))
        nb["cells"].append(
            code_cell(
                f"q = {json.dumps(item['question'])}\n"
                "session.add('user', q)\n"
                "resp = orch.handle(q, session)\n"
                "session.add('assistant', resp.answer)\n"
                "print('Intent:', resp.intent)\n"
                "print('Sub-agents:', resp.sub_agents_used)\n"
                "print('Latency ms:', round(resp.latency_ms, 1))\n"
                "print('Validation:', resp.validation_score)\n"
                "print('\\n--- Answer ---\\n')\n"
                "print(resp.answer[:2000])"
            )
        )
        nb["cells"].append(
            md_cell(
                f"**Intent:** `{item['intent']}`  \n"
                f"**Sub-agents:** `{item['sub_agents']}`  \n"
                f"**Latency:** {item['latency_ms']} ms  \n"
                f"**Validation score:** {item['validation_score']}  \n\n"
                f"### Prerun answer\n\n{item['answer']}"
            )
        )

    out = ROOT / "notebooks" / "sample_qa_demo.ipynb"
    out.write_text(json.dumps(nb, indent=1), encoding="utf-8")
    out_json = ROOT / "output" / "sample_qa_results.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Wrote {out} ({len(results)} samples)")


if __name__ == "__main__":
    main()
