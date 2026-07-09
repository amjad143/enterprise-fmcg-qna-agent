"""CLI entrypoint for local testing."""

from __future__ import annotations

import sys
import uuid

from src.agent.orchestrator import FMCGQnAOrchestrator
from src.utils.memory import ConversationMemory


def main() -> None:
    session = ConversationMemory(session_id=str(uuid.uuid4()))
    orch = FMCGQnAOrchestrator()
    print("FMCG QNA Agent — type 'exit' to quit\n")
    while True:
        try:
            q = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q or q.lower() in {"exit", "quit"}:
            break
        session.add("user", q)
        resp = orch.handle(q, session)
        session.add("assistant", resp.answer)
        print(f"\n[{resp.intent}] ({resp.latency_ms:.0f} ms)")
        if resp.clarification:
            print(f"Clarification: {resp.clarification}")
        print(resp.answer)
        if resp.follow_up_suggestions:
            print("\nSuggested follow-ups:", " | ".join(resp.follow_up_suggestions))
        print()


if __name__ == "__main__":
    main()
