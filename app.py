"""FastAPI service for the FMCG QNA agent."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.agent.orchestrator import FMCGQnAOrchestrator
from src.utils.memory import MemoryStore

app = FastAPI(
    title="FMCG Enterprise QNA Agent",
    description="Multi-agent Insights Copilot prototype for AB InBev GCC assessment",
    version="1.0.0",
)

orchestrator = FMCGQnAOrchestrator()
memory_store = MemoryStore()


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    session_id: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    intent: str
    sub_agents_used: list[str]
    sources: list[str]
    follow_up_suggestions: list[str]
    validation_score: float
    latency_ms: float
    clarification: str = ""


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/metadata")
def metadata() -> dict[str, Any]:
    from src.tools.metadata import get_business_metadata

    return get_business_metadata()


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    session_id = req.session_id or str(uuid.uuid4())
    mem = memory_store.get(session_id)
    mem.add("user", req.message)
    result = orchestrator.handle(req.message, mem)
    mem.add("assistant", result.answer)
    return ChatResponse(
        session_id=session_id,
        answer=result.answer,
        intent=result.intent,
        sub_agents_used=result.sub_agents_used,
        sources=result.sources,
        follow_up_suggestions=result.follow_up_suggestions,
        validation_score=result.validation_score,
        latency_ms=result.latency_ms,
        clarification=result.clarification,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
