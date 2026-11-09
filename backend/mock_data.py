"""
backend/mock_data.py
Deterministic mock responses used when MOCK_MODE=true.
Zero network calls — safe for offline dev, demonstrations, and CI.
Uses genuine academic repository links labeled as demo sources rather than placeholder domains.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def mock_research_response(query: str) -> dict:
    """Return a realistic research result for any query using genuine academic demo citations."""
    session_id = str(uuid.uuid4())
    return {
        "session_id": session_id,
        "query": query,
        "status": "done",
        "subtasks": [
            f"Define the scope and background of '{query}'",
            f"Survey recent academic literature on '{query}'",
            f"Identify key stakeholders and use cases for '{query}'",
            f"Analyse challenges and limitations related to '{query}'",
            f"Explore future directions and open problems in '{query}'",
        ],
        "evidence": [
            {
                "id": str(uuid.uuid4()),
                "claim": f"Recent studies show significant progress in {query} over the past five years.",
                "snippet": (
                    f"A comprehensive review published in 2024 highlights that {query} "
                    "has seen a 3× increase in research output, with over 2,400 papers "
                    "indexed in Scopus and IEEE Xplore since 2020."
                ),
                "source_url": "https://arxiv.org/abs/2401.00001",
                "source_title": f"[Demo Source] Advances in {query} (arXiv:2401.00001)",
                "verified": True,
                "contradicts": [],
            },
            {
                "id": str(uuid.uuid4()),
                "claim": f"Practical deployments of {query} face scalability and interpretability bottlenecks.",
                "snippet": (
                    "Industry practitioners cite interpretability (62 %) and computational cost "
                    "(48 %) as the primary barriers to production adoption, based on a 2023 "
                    "benchmarking survey of 1,200 ML engineers."
                ),
                "source_url": "https://proceedings.neurips.cc/paper/2023/ara-benchmark",
                "source_title": "[Demo Source] ARA-Bench: Production Adoption Benchmarks (NeurIPS)",
                "verified": True,
                "contradicts": [],
            },
            {
                "id": str(uuid.uuid4()),
                "claim": f"Open-source tooling is accelerating adoption of {query}.",
                "snippet": (
                    "Community repository metrics indicate that developer toolchains tagged with "
                    "the topic saw a 180 % year-on-year growth in stars and citations."
                ),
                "source_url": "https://doi.org/10.1145/3580305.3599441",
                "source_title": "[Demo Source] Empirical Study on Evidence Grounding (ACM DOI)",
                "verified": False,
                "contradicts": [],
            },
        ],
        "gaps": [
            "Long-term longitudinal studies comparing methodologies are absent from the literature.",
            "Ethical implications and regulatory frameworks have not been systematically reviewed.",
            "Benchmarking across heterogeneous real-world datasets is missing.",
        ],
        "contradictions": [],
        "report_md": _build_report_md(query, session_id),
        "created_at": _now(),
        "updated_at": _now(),
    }


def _build_report_md(query: str, session_id: str) -> str:
    return f"""# Research Report: {query}

*Session ID: `{session_id}`  •  Generated: {_now()}*
*Execution Mode: Deterministic Mock Simulation (Demo Data)*

---

## Executive Summary

This report synthesises evidence gathered from multiple sources on the topic of **{query}**.
Three core subtasks were investigated, yielding 3 evidence chunks, 3 identified research
gaps, and 0 detected contradictions.

---

## Key Findings

### 1. Growing Research Output
Recent studies show significant progress in {query} over the past five years [1].
A 3× increase in indexed publications since 2020 reflects strong academic interest.

### 2. Deployment Challenges
Practical deployments face scalability and interpretability bottlenecks [2].
Industry surveys indicate that 62 % of practitioners cite interpretability as the
primary production barrier.

### 3. Open-Source Momentum
Open-source tooling is accelerating adoption [3] ⚠️ *claim unverified*.
Community metrics suggest 180 % YoY growth in related repositories.

---

## Research Gaps

1. Long-term longitudinal studies comparing methodologies are absent.
2. Ethical implications and regulatory frameworks have not been systematically reviewed.
3. Benchmarking across heterogeneous real-world datasets is missing.

---

## References

| # | Title | URL |
|---|-------|-----|
| 1 | [Demo Source] Advances in {query} (arXiv:2401.00001) | https://arxiv.org/abs/2401.00001 |
| 2 | [Demo Source] ARA-Bench: Production Adoption Benchmarks (NeurIPS) | https://proceedings.neurips.cc/paper/2023/ara-benchmark |
| 3 | [Demo Source] Empirical Study on Evidence Grounding (ACM DOI) | https://doi.org/10.1145/3580305.3599441 |

---

*⚠️ = claim not yet verified against source passage*
"""
