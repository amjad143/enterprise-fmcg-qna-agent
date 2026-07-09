"""Main orchestrator — routes to sub-agents and synthesizes final answers."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from src.config import DEMO_MODE, OPENAI_API_KEY, OPENAI_MODEL_SYNTHESIS
from src.subagents.coding import run_coding_agent
from src.subagents.metadata_agent import run_metadata_agent
from src.subagents.structured import SubAgentResult, run_structured_agent
from src.subagents.unstructured import run_unstructured_agent
from src.subagents.web import run_web_agent
from src.utils.formatting import append_limitations
from src.utils.intent import Intent, IntentResult, classify_intent
from src.utils.memory import ConversationMemory
from src.utils.normalize import normalize_query
from src.utils.validation import validate_answer


@dataclass
class AgentResponse:
    answer: str
    intent: str
    sub_agents_used: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    follow_up_suggestions: list[str] = field(default_factory=list)
    validation_score: float = 1.0
    latency_ms: float = 0.0
    model_usage: dict = field(default_factory=dict)
    clarification: str = ""


CAPABILITIES_TEXT = """I am the **AB InBev GCC Insights Copilot** prototype. I can help with:

- **Structured analytics** — revenue, volume, ROI, distribution from SQL datasets
- **Policy & strategy documents** — brand playbooks with citations
- **Hybrid Q&A** — combine numbers + narrative context
- **Comparisons & trends** — across brands, regions, and quarters
- **Metadata discovery** — available KPIs, tables, and documents
- **Coding analytics** — pandas summaries on FMCG data
- **External context** — industry snippets (demo mode)

Ask me things like: *What was Budweiser revenue in North America for Q2 2024?* or
*Compare Corona ROI vs spend in LATAM.*"""


def _synthesize(question: str, sub_results: list[SubAgentResult], history: list[dict]) -> str:
    context = "\n\n".join(f"[{r.agent}]\n{r.content}" for r in sub_results)
    if DEMO_MODE or not OPENAI_API_KEY:
        parts = ["Based on internal FMCG data and documents:\n"]
        parts.extend(r.content for r in sub_results)
        parts.append(
            "\n**Synthesis**: Combined structured metrics and policy documents "
            "for the same brands, regions, and quarters."
        )
        return "\n\n".join(parts)

    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_API_KEY)
    hist = "\n".join(f"{h['role']}: {h['content'][:300]}" for h in history[-6:])
    prompt = (
        "You are an enterprise FMCG analytics copilot. Synthesize a clear markdown answer "
        "with tables where useful, cite document sources, state assumptions, use units "
        "(USD M, HL, %). Sub-agent outputs:\n"
        f"{context}\n\nConversation:\n{hist}\n\nUser question: {question}"
    )
    resp = client.chat.completions.create(
        model=OPENAI_MODEL_SYNTHESIS,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=900,
    )
    return resp.choices[0].message.content or context


def _follow_ups(intent: IntentResult, question: str) -> list[str]:
    suggestions = []
    brands = intent.entities.get("brands") or ["Budweiser"]
    regions = intent.entities.get("regions") or ["North America"]
    b, r = brands[0], regions[0]
    if intent.intent in (Intent.STRUCTURED, Intent.HYBRID, Intent.COMPARISON, Intent.TEMPORAL):
        suggestions.append(f"How does {b} distribution look in {r} for Q3 2024?")
        suggestions.append(f"Show marketing ROI trend for {b} in {r}.")
    if intent.intent == Intent.UNSTRUCTURED:
        suggestions.append("What does the Corona playbook say about summer campaigns?")
    suggestions.append("What KPIs and tables are available?")
    return suggestions[:3]


class FMCGQnAOrchestrator:
    """ReAct-style orchestrator: intent validate → sub-agents → synthesize → validate."""

    def __init__(self) -> None:
        self.model_usage = {"router": OPENAI_MODEL_SYNTHESIS, "calls": 0}

    def handle(self, question: str, memory: ConversationMemory) -> AgentResponse:
        t0 = time.perf_counter()
        query = normalize_query(question)
        history = memory.as_messages()

        intent = classify_intent(query, history)
        if intent.intent == Intent.GREETING:
            return AgentResponse(
                answer="Hello! I'm the FMCG Insights Copilot for AB InBev GCC. "
                "Ask me about sales, marketing, distribution, or brand strategy documents.",
                intent=intent.intent.value,
                follow_up_suggestions=["What can you do?", "List available KPIs"],
                latency_ms=(time.perf_counter() - t0) * 1000,
            )
        if intent.intent == Intent.CAPABILITIES:
            return AgentResponse(
                answer=CAPABILITIES_TEXT,
                intent=intent.intent.value,
                latency_ms=(time.perf_counter() - t0) * 1000,
            )
        if intent.intent == Intent.OUT_OF_SCOPE:
            return AgentResponse(
                answer="That request is outside my supported business domains "
                "(FMCG sales, marketing, distribution, and internal policy documents). "
                "Please ask about brands, regions, KPIs, or strategy docs.",
                intent=intent.intent.value,
                latency_ms=(time.perf_counter() - t0) * 1000,
            )
        if intent.intent == Intent.CLARIFICATION_NEEDED:
            return AgentResponse(
                answer=intent.clarification_question or "I need a bit more detail to run the right analysis.",
                intent=intent.intent.value,
                clarification=intent.clarification_question,
                follow_up_suggestions=[intent.clarification_question] if intent.clarification_question else [],
                latency_ms=(time.perf_counter() - t0) * 1000,
            )

        sub_results: list[SubAgentResult] = []
        agents = intent.sub_agents or ["unstructured"]
        if intent.intent == Intent.METADATA:
            agents = ["metadata"]
        for name in agents:
            if name == "structured":
                sub_results.append(run_structured_agent(query, intent.entities))
            elif name == "unstructured":
                sub_results.append(run_unstructured_agent(query, intent.entities))
            elif name == "web_search":
                sub_results.append(run_web_agent(query, intent.entities))
            elif name == "coding":
                sub_results.append(run_coding_agent(query, intent.entities))
            elif name == "metadata":
                sub_results.append(run_metadata_agent(query, intent.entities))

        answer = _synthesize(query, sub_results, history)
        sources = []
        for r in sub_results:
            sources.extend(r.sources)

        limitations = []
        if not sub_results:
            limitations.append("No sub-agent produced data; answer may be incomplete.")
        if any(r.error for r in sub_results):
            limitations.append("One or more data sources returned errors (see sub-agent output).")
        answer = append_limitations(answer, limitations)

        validation = validate_answer(query, answer, sources)
        if validation.retry_recommended and not DEMO_MODE:
            sub_results.append(run_structured_agent(query, intent.entities))
            answer = _synthesize(query, sub_results, history)
            validation = validate_answer(query, answer, sources)

        latency = (time.perf_counter() - t0) * 1000
        self.model_usage["calls"] += 1

        return AgentResponse(
            answer=answer,
            intent=intent.intent.value,
            sub_agents_used=[r.agent for r in sub_results],
            sources=list(dict.fromkeys(sources))[:10],
            follow_up_suggestions=_follow_ups(intent, query),
            validation_score=validation.score,
            latency_ms=latency,
            model_usage=dict(self.model_usage),
        )
