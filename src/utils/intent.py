"""Intent classification and validation before retrieval."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from src.config import DEMO_MODE, OPENAI_API_KEY, OPENAI_MODEL_ROUTER
from src.utils.normalize import detect_mixed_language, normalize_query


class Intent(str, Enum):
    GREETING = "greeting"
    CAPABILITIES = "capabilities"
    OUT_OF_SCOPE = "out_of_scope"
    CLARIFICATION_NEEDED = "clarification_needed"
    STRUCTURED = "structured"
    UNSTRUCTURED = "unstructured"
    HYBRID = "hybrid"
    WEB_SEARCH = "web_search"
    CODING = "coding"
    METADATA = "metadata"
    COMPARISON = "comparison"
    TEMPORAL = "temporal"


@dataclass
class IntentResult:
    intent: Intent
    confidence: float
    entities: dict[str, Any] = field(default_factory=dict)
    clarification_question: str = ""
    sub_agents: list[str] = field(default_factory=list)
    notes: str = ""


GREETING_PATTERNS = re.compile(
    r"^(hi|hello|hey|good\s+(morning|afternoon|evening)|namaste|hola)\b",
    re.I,
)
CAPABILITY_PATTERNS = re.compile(
    r"(what can you do|capabilities|help me|how do you work|features)",
    re.I,
)
OUT_OF_SCOPE_PATTERNS = re.compile(
    r"(weather|stock price|bitcoin|personal medical|legal advice|write my homework)",
    re.I,
)
METADATA_PATTERNS = re.compile(
    r"(what (kpis|datasets|tables|dimensions|brands|regions)|list (kpis|tables|brands)|metadata)",
    re.I,
)
STRUCTURED_PATTERNS = re.compile(
    r"(revenue|volume|sales|roi|spend|distribution|out_of_stock|market_share|sql|table|quarter|q[1-4])",
    re.I,
)
UNSTRUCTURED_PATTERNS = re.compile(
    r"(policy|playbook|strategy|guideline|document|according to|source|cite)",
    re.I,
)
WEB_PATTERNS = re.compile(
    r"(latest news|industry trend|competitor|external|internet|web search|market news)",
    re.I,
)
CODING_PATTERNS = re.compile(
    r"(python|code|calculate|compute|pandas|plot|script|run analysis)",
    re.I,
)
COMPARISON_PATTERNS = re.compile(r"(compare|vs\.?|versus|difference between|higher than)", re.I)
TEMPORAL_PATTERNS = re.compile(
    r"(yoy|year over year|qoq|quarter over quarter|trend|historical|q[1-4]\s*20\d{2})",
    re.I,
)


COUNTRIES = [
    "USA", "Canada", "Mexico", "UK", "Germany", "Belgium",
    "Brazil", "Colombia", "Argentina", "China", "Japan", "India",
]


def _extract_entities(query: str) -> dict[str, Any]:
    entities: dict[str, Any] = {}
    brands = ["Budweiser", "Corona", "Stella Artois", "Michelob Ultra", "Beck's"]
    regions = ["North America", "EMEA", "LATAM", "APAC"]
    for b in brands:
        if b.lower() in query.lower():
            entities.setdefault("brands", []).append(b)
    for r in regions:
        if r.lower() in query.lower():
            entities.setdefault("regions", []).append(r)
    for c in COUNTRIES:
        if re.search(rf"\b{re.escape(c)}\b", query, re.I):
            entities.setdefault("countries", []).append(c)
    q_match = re.search(r"Q[1-4]\s*20\d{2}", query, re.I)
    if q_match:
        entities["quarter"] = q_match.group(0).upper().replace("  ", " ")
    if detect_mixed_language(query):
        entities["mixed_language"] = True
    return entities


def _rule_based_intent(query: str) -> IntentResult:
    q = normalize_query(query)
    entities = _extract_entities(q)

    if GREETING_PATTERNS.search(q):
        return IntentResult(Intent.GREETING, 0.95, entities, sub_agents=[])
    if CAPABILITY_PATTERNS.search(q):
        return IntentResult(Intent.CAPABILITIES, 0.92, entities, sub_agents=[])
    if OUT_OF_SCOPE_PATTERNS.search(q):
        return IntentResult(Intent.OUT_OF_SCOPE, 0.9, entities, sub_agents=[])

    if METADATA_PATTERNS.search(q):
        return IntentResult(Intent.METADATA, 0.88, entities, sub_agents=["metadata"])

    # Document/policy questions should not be blocked by KPI tokens in the text.
    if UNSTRUCTURED_PATTERNS.search(q) and re.search(
        r"(policy|playbook|strategy|guideline|according to)", q, re.I
    ):
        return IntentResult(Intent.UNSTRUCTURED, 0.9, entities, sub_agents=["unstructured"])

    if CODING_PATTERNS.search(q):
        return IntentResult(Intent.CODING, 0.88, entities, sub_agents=["coding"])

    # Ambiguous analytics without brand/region/KPI — but allow aggregate queries
    aggregate_ok = re.search(
        r"(all brands|top brands|total|company|overall|by brand|each brand)", q, re.I
    )
    if (
        STRUCTURED_PATTERNS.search(q)
        and not entities.get("brands")
        and not entities.get("regions")
        and not aggregate_ok
    ):
        if not re.search(r"(all brands|total|company|overall)", q, re.I):
            return IntentResult(
                Intent.CLARIFICATION_NEEDED,
                0.75,
                entities,
                clarification_question=(
                    "Which brand and region should I use? "
                    "For example: Budweiser in North America for Q2 2024."
                ),
                sub_agents=[],
            )

    sub: list[str] = []
    if STRUCTURED_PATTERNS.search(q) or COMPARISON_PATTERNS.search(q) or TEMPORAL_PATTERNS.search(q):
        sub.append("structured")
    if UNSTRUCTURED_PATTERNS.search(q):
        sub.append("unstructured")
    if WEB_PATTERNS.search(q):
        sub.append("web_search")
    if CODING_PATTERNS.search(q):
        sub.append("coding")

    if not sub:
        if entities.get("brands") or entities.get("regions"):
            sub = ["structured", "unstructured"]
        else:
            sub = ["unstructured"]

    if len(sub) > 1 and "structured" in sub and "unstructured" in sub:
        intent = Intent.HYBRID
    elif "coding" in sub and len(sub) == 1:
        intent = Intent.CODING
    elif "web_search" in sub and "structured" not in sub:
        intent = Intent.WEB_SEARCH
    elif COMPARISON_PATTERNS.search(q):
        intent = Intent.COMPARISON
    elif TEMPORAL_PATTERNS.search(q):
        intent = Intent.TEMPORAL
    elif sub == ["structured"]:
        intent = Intent.STRUCTURED
    elif sub == ["unstructured"]:
        intent = Intent.UNSTRUCTURED
    else:
        intent = Intent.HYBRID

    return IntentResult(intent, 0.8, entities, sub_agents=sub)


def classify_intent(query: str, history: list[dict] | None = None) -> IntentResult:
    """Validate intent before data retrieval. Uses rules; optional LLM refine."""
    result = _rule_based_intent(query)
    if DEMO_MODE or not OPENAI_API_KEY:
        return result

    try:
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY)
        hist = ""
        if history:
            hist = "\n".join(f"{h['role']}: {h['content'][:200]}" for h in history[-4:])
        prompt = (
            "Classify FMCG enterprise QNA intent. Return JSON only with keys: "
            "intent, confidence, sub_agents (list), clarification_question (or empty).\n"
            f"History:\n{hist}\nQuery: {query}\n"
            f"Rule guess: {result.intent.value}, sub_agents={result.sub_agents}"
        )
        resp = client.chat.completions.create(
            model=OPENAI_MODEL_ROUTER,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=200,
        )
        raw = resp.choices[0].message.content or ""
        m = re.search(r"\{.*\}", raw, re.S)
        if m:
            data = json.loads(m.group())
            intent_str = data.get("intent", result.intent.value)
            try:
                intent = Intent(intent_str)
            except ValueError:
                intent = result.intent
            return IntentResult(
                intent=intent,
                confidence=float(data.get("confidence", result.confidence)),
                entities=result.entities,
                clarification_question=data.get("clarification_question", ""),
                sub_agents=data.get("sub_agents") or result.sub_agents,
            )
    except Exception:
        pass
    return result
