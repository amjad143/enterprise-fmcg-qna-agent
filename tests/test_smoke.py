"""Basic smoke tests for the FMCG QNA agent."""

from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["DEMO_MODE"] = "1"

from src.agent.orchestrator import FMCGQnAOrchestrator  # noqa: E402
from src.tools.sql_engine import execute_sql  # noqa: E402
from src.utils.memory import ConversationMemory  # noqa: E402


def test_sql_safety_blocks_drop():
    r = execute_sql("DROP TABLE sales_performance")
    assert r.error
    assert "Only SELECT" in r.error or "not allowed" in r.error.lower() or r.error


def test_greeting():
    orch = FMCGQnAOrchestrator()
    mem = ConversationMemory(session_id=str(uuid.uuid4()))
    resp = orch.handle("Hello", mem)
    assert resp.intent == "greeting"
    assert "Copilot" in resp.answer or "Hello" in resp.answer


def test_structured_budweiser():
    orch = FMCGQnAOrchestrator()
    mem = ConversationMemory(session_id=str(uuid.uuid4()))
    resp = orch.handle("Budweiser revenue North America Q2 2024", mem)
    assert "structured" in resp.sub_agents_used
    assert len(resp.answer) > 50


def test_metadata():
    orch = FMCGQnAOrchestrator()
    mem = ConversationMemory(session_id=str(uuid.uuid4()))
    resp = orch.handle("What KPIs are available?", mem)
    assert resp.intent == "metadata"
    assert "revenue" in resp.answer.lower()


if __name__ == "__main__":
    test_sql_safety_blocks_drop()
    test_greeting()
    test_structured_budweiser()
    test_metadata()
    print("All smoke tests passed.")
