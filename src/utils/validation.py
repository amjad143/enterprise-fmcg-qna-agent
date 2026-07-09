"""Answer validation and quality checks."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class ValidationResult:
    passed: bool
    score: float
    issues: list[str]
    retry_recommended: bool = False


def validate_answer(question: str, answer: str, sources: list[str] | None = None) -> ValidationResult:
    issues: list[str] = []
    if not answer or len(answer.strip()) < 20:
        issues.append("Answer too short or empty")
    if re.search(r"(I don't know|cannot help|as an AI)", answer, re.I):
        issues.append("Low-confidence phrasing detected")
    if re.search(r"(revenue|volume|roi|distribution)", question, re.I):
        if not re.search(r"(\d|table|\||%)", answer):
            issues.append("Numeric question lacks figures or table")
    if re.search(r"(policy|document|strategy)", question, re.I) and sources:
        if not any(s in answer for s in sources[:2]):
            issues.append("Missing source citation for document question")

    score = max(0.0, 1.0 - 0.2 * len(issues))
    return ValidationResult(
        passed=score >= 0.6,
        score=score,
        issues=issues,
        retry_recommended=bool(issues) and score < 0.6,
    )
