#!/usr/bin/env python3
"""Run sample questions and save agent responses to output/."""

from __future__ import annotations

import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DEMO_MODE", "1")

from src.agent.orchestrator import FMCGQnAOrchestrator  # noqa: E402
from src.utils.memory import ConversationMemory  # noqa: E402

OUTPUT_DIR = ROOT / "output"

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
    "What is Budweiser distribution in Germany for Q3 2024?",
    "Show me metadata for available brands and regions",
]


def _slug(text: str, idx: int) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower())[:50].strip("_")
    return f"{idx:02d}_{s or 'question'}"


def _format_markdown(item: dict) -> str:
    lines = [
        f"# Question {item['index']}",
        "",
        f"**Question:** {item['question']}",
        "",
        f"- **Intent:** `{item['intent']}`",
        f"- **Sub-agents:** `{', '.join(item['sub_agents_used']) or 'none'}`",
        f"- **Latency:** {item['latency_ms']} ms",
        f"- **Validation score:** {item['validation_score']}",
        f"- **Sources:** {', '.join(item['sources'][:5]) or 'n/a'}",
        "",
    ]
    if item.get("clarification"):
        lines.extend([f"**Clarification:** {item['clarification']}", ""])
    if item.get("follow_up_suggestions"):
        lines.append("**Suggested follow-ups:**")
        for fu in item["follow_up_suggestions"]:
            lines.append(f"- {fu}")
        lines.append("")
    lines.extend(["## Answer", "", item["answer"], ""])
    return "\n".join(lines)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    orch = FMCGQnAOrchestrator()
    mem = ConversationMemory(session_id=str(uuid.uuid4()))

    results: list[dict] = []
    for i, question in enumerate(QUESTIONS, start=1):
        mem.add("user", question)
        resp = orch.handle(question, mem)
        mem.add("assistant", resp.answer)

        item = {
            "index": i,
            "question": question,
            "intent": resp.intent,
            "sub_agents_used": resp.sub_agents_used,
            "sources": resp.sources,
            "follow_up_suggestions": resp.follow_up_suggestions,
            "validation_score": resp.validation_score,
            "latency_ms": round(resp.latency_ms, 2),
            "clarification": resp.clarification,
            "model_usage": resp.model_usage,
            "answer": resp.answer,
        }
        results.append(item)

        slug = _slug(question, i)
        (OUTPUT_DIR / f"{slug}.md").write_text(_format_markdown(item), encoding="utf-8")

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "demo_mode": os.environ.get("DEMO_MODE", "1"),
        "session_id": mem.session_id,
        "total_questions": len(results),
        "responses": results,
    }

    (OUTPUT_DIR / "all_responses.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    summary_lines = [
        "# FMCG QNA Agent — Run Output",
        "",
        f"Generated: {payload['generated_at']}",
        f"Demo mode: {payload['demo_mode']}",
        f"Total questions: {payload['total_questions']}",
        "",
        "---",
        "",
    ]
    for item in results:
        summary_lines.append(_format_markdown(item))
        summary_lines.append("---\n")

    (OUTPUT_DIR / "responses_summary.md").write_text("\n".join(summary_lines), encoding="utf-8")

    print(f"Saved {len(results)} responses to {OUTPUT_DIR}")
    print(f"  - all_responses.json")
    print(f"  - responses_summary.md")
    print(f"  - {len(results)} individual .md files")


if __name__ == "__main__":
    main()
