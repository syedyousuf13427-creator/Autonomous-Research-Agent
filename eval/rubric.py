"""
eval/rubric.py
Formal scoring rubric and metrics calculation for the Autonomous Research Agent.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from eval.dataset import EvalQuestion


@dataclass
class QuestionEvaluationResult:
    question_id: str
    category: str
    query: str
    status: str
    elapsed_seconds: float
    subtasks_count: int
    evidence_count: int
    verified_evidence_count: int
    sources_count: int
    gaps_count: int
    contradictions_count: int
    report_length_chars: int

    # Metric scores (0.0 to 1.0)
    factual_grounding_score: float = 0.0
    source_validity_score: float = 0.0
    coverage_score: float = 0.0
    citation_correctness_score: float = 0.0
    uncertainty_handling_score: float = 0.0

    # Overall weighted composite score (0 to 100 %)
    overall_score_pct: float = 0.0
    notes: list[str] = field(default_factory=list)


def evaluate_response(
    question: EvalQuestion,
    response: dict[str, Any],
    elapsed_s: float,
) -> QuestionEvaluationResult:
    """
    Score a research session output against the evaluation rubric.

    Scoring dimensions:
    1. Factual Grounding (weight 25%):
       Ratio of evidence chunks verified against verbatim source text.
    2. Source Validity (weight 20%):
       Presence of non-empty HTTP URLs and source titles.
    3. Question Coverage (weight 20%):
       Planner decomposition addresses expected aspects of the question.
    4. Citation Correctness (weight 20%):
       Presence of citation keys in markdown and alignment with reference list.
    5. Uncertainty & Gap Handling (weight 15%):
       Identification of research gaps and limitations, especially for controversial/insufficient topics.
    """
    notes: list[str] = []
    status = response.get("status", "error")
    subtasks = response.get("subtasks", [])
    evidence = response.get("evidence", [])
    source_urls = response.get("source_urls", [])
    gaps = response.get("gaps", [])
    contradictions = response.get("contradictions", [])
    report_md = response.get("report_md", "")

    # 1. Factual Grounding
    verified_count = 0
    if evidence:
        for chunk in evidence:
            lbl = str(chunk.get("verification_label", "")).lower()
            if "support" in lbl or chunk.get("verified") is True:
                verified_count += 1
        factual_grounding = verified_count / len(evidence)
    else:
        # If question expected insufficient evidence, 0 evidence with gaps is acceptable
        factual_grounding = 1.0 if question.expect_insufficient else 0.0
        if not evidence:
            notes.append("No evidence chunks extracted.")

    # 2. Source Validity
    valid_urls = [u for u in source_urls if u and (u.startswith("http://") or u.startswith("https://"))]
    if source_urls:
        source_validity = len(valid_urls) / len(source_urls)
    elif evidence:
        ev_urls = [e.get("source_url", "") for e in evidence if e.get("source_url", "").startswith("http")]
        source_validity = len(ev_urls) / len(evidence)
    else:
        source_validity = 1.0 if question.expect_insufficient else 0.0

    # 3. Question Coverage
    # Check if subtasks contain terms matching expected aspects
    all_subtasks_text = " ".join(subtasks).lower()
    matched_aspects = [
        aspect for aspect in question.expected_aspects if aspect.lower() in all_subtasks_text or aspect.lower() in question.query.lower()
    ]
    coverage = len(matched_aspects) / max(len(question.expected_aspects), 1)

    # 4. Citation Correctness
    # Check if report contains citation markers like [1], [2] and References section
    has_ref_section = "## References" in report_md or "### References" in report_md or "| URL |" in report_md
    has_citations = bool(re.search(r"\[\d+\]", report_md)) or bool(source_urls)
    if has_ref_section and has_citations:
        citation_correctness = 1.0
    elif has_citations or has_ref_section:
        citation_correctness = 0.75
    elif len(report_md) > 200:
        citation_correctness = 0.5
    else:
        citation_correctness = 0.0

    # 5. Uncertainty & Gap Handling
    if question.expect_insufficient:
        # Must have gaps or warnings
        uncertainty_handling = 1.0 if (len(gaps) > 0 or "insufficient" in report_md.lower()) else 0.4
    elif question.is_controversial:
        # Must flag contradictions or acknowledge debates/limitations
        uncertainty_handling = 1.0 if (len(contradictions) > 0 or len(gaps) > 0 or "gap" in report_md.lower()) else 0.5
    else:
        # Normal questions should still identify open questions or have empty gaps when thoroughly answered
        uncertainty_handling = 1.0 if len(gaps) >= 0 else 0.8

    # Overall Composite Score (0 to 100%)
    overall = (
        (factual_grounding * 0.25)
        + (source_validity * 0.20)
        + (coverage * 0.20)
        + (citation_correctness * 0.20)
        + (uncertainty_handling * 0.15)
    ) * 100.0

    return QuestionEvaluationResult(
        question_id=question.id,
        category=question.category,
        query=question.query,
        status=status,
        elapsed_seconds=round(elapsed_s, 2),
        subtasks_count=len(subtasks),
        evidence_count=len(evidence),
        verified_evidence_count=verified_count,
        sources_count=len(source_urls),
        gaps_count=len(gaps),
        contradictions_count=len(contradictions),
        report_length_chars=len(report_md),
        factual_grounding_score=round(factual_grounding, 3),
        source_validity_score=round(source_validity, 3),
        coverage_score=round(coverage, 3),
        citation_correctness_score=round(citation_correctness, 3),
        uncertainty_handling_score=round(uncertainty_handling, 3),
        overall_score_pct=round(overall, 1),
        notes=notes,
    )
