"""Unstructured document retrieval with citations."""

from __future__ import annotations

import re
from dataclasses import dataclass

from src.config import DOCS_DIR


@dataclass
class DocChunk:
    doc_id: str
    title: str
    text: str
    score: float
    tags: list[str]


def _load_documents() -> list[dict]:
    docs = []
    for path in sorted(DOCS_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        tags = re.findall(r"\*\*Entity tags:\*\*\s*(.+)", text)
        tag_list = [t.strip() for t in tags[0].split(",")] if tags else []
        doc_id = path.stem
        docs.append({"path": path, "doc_id": doc_id, "title": path.stem.replace("_", " ").title(), "text": text, "tags": tag_list})
    return docs


def _chunk_text(text: str, size: int = 500) -> list[str]:
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, buf = [], ""
    for p in paras:
        if len(buf) + len(p) < size:
            buf = (buf + "\n\n" + p).strip()
        else:
            if buf:
                chunks.append(buf)
            buf = p
    if buf:
        chunks.append(buf)
    return chunks


class SimpleRAG:
    """Lightweight TF-IDF style retrieval (no heavy deps required for demo)."""

    def __init__(self) -> None:
        self.chunks: list[DocChunk] = []
        self._build_index()

    def _build_index(self) -> None:
        for doc in _load_documents():
            for i, ch in enumerate(_chunk_text(doc["text"])):
                self.chunks.append(
                    DocChunk(
                        doc_id=f"{doc['doc_id']}#chunk{i}",
                        title=doc["title"],
                        text=ch,
                        score=0.0,
                        tags=doc["tags"],
                    )
                )

    def _score(self, query: str, chunk: DocChunk) -> float:
        q_tokens = set(re.findall(r"\w+", query.lower()))
        c_tokens = set(re.findall(r"\w+", chunk.text.lower()))
        if not q_tokens:
            return 0.0
        overlap = len(q_tokens & c_tokens) / len(q_tokens)
        tag_bonus = 0.1 * sum(1 for t in chunk.tags if t.lower() in query.lower())
        return overlap + tag_bonus

    def retrieve(
        self,
        query: str,
        top_k: int = 3,
        tags: list[str] | None = None,
        recency_hint: str | None = None,
    ) -> list[DocChunk]:
        scored = []
        for ch in self.chunks:
            if tags and not any(t.lower() in " ".join(ch.tags).lower() for t in tags):
                continue
            s = self._score(query, ch)
            if recency_hint and recency_hint.lower() in ch.text.lower():
                s += 0.05
            if s > 0.05:
                scored.append(DocChunk(ch.doc_id, ch.title, ch.text, s, ch.tags))
        scored.sort(key=lambda x: x.score, reverse=True)
        return scored[:top_k]


_rag: SimpleRAG | None = None


def get_rag() -> SimpleRAG:
    global _rag
    if _rag is None:
        _rag = SimpleRAG()
    return _rag


def format_citations(chunks: list[DocChunk]) -> str:
    lines = []
    for c in chunks:
        src = c.doc_id.split("#")[0]
        lines.append(f"- [{c.title}]({src}) (score={c.score:.2f})")
    return "\n".join(lines)
