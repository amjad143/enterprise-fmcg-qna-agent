"""Conversation memory with optimization for long sessions."""

from __future__ import annotations

from dataclasses import dataclass, field

from src.config import MAX_HISTORY_TURNS, MEMORY_SUMMARY_THRESHOLD


@dataclass
class ConversationMemory:
    session_id: str
    turns: list[dict] = field(default_factory=list)
    summary: str = ""

    def add(self, role: str, content: str) -> None:
        self.turns.append({"role": role, "content": content})
        if len(self.turns) > MAX_HISTORY_TURNS * 2:
            self._compress()

    def _compress(self) -> None:
        """Keep recent turns; summarize older ones (rule-based for demo)."""
        if len(self.turns) <= MEMORY_SUMMARY_THRESHOLD * 2:
            return
        old = self.turns[:-MEMORY_SUMMARY_THRESHOLD]
        recent = self.turns[-MEMORY_SUMMARY_THRESHOLD:]
        topics = []
        for t in old:
            if t["role"] == "user":
                topics.append(t["content"][:80])
        self.summary = "Earlier topics: " + "; ".join(topics[-5:])
        self.turns = recent

    def as_messages(self) -> list[dict]:
        msgs = []
        if self.summary:
            msgs.append({"role": "system", "content": self.summary})
        return msgs + self.turns

    def last_user_query(self) -> str:
        for t in reversed(self.turns):
            if t["role"] == "user":
                return t["content"]
        return ""


class MemoryStore:
    def __init__(self) -> None:
        self._sessions: dict[str, ConversationMemory] = {}

    def get(self, session_id: str) -> ConversationMemory:
        if session_id not in self._sessions:
            self._sessions[session_id] = ConversationMemory(session_id=session_id)
        return self._sessions[session_id]
