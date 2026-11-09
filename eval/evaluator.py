"""
eval/evaluator.py
Reproducible evaluation runner executing the 10-question benchmark.
Supports both mock mode (for deterministic offline testing) and live mode.
"""
from __future__ import annotations

import json
import logging
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

from eval.dataset import BENCHMARK_DATASET, EvalQuestion
from eval.rubric import QuestionEvaluationResult, evaluate_response

logger = logging.getLogger(__name__)


async def run_single_evaluation(
    question: EvalQuestion,
    mock: bool = True,
    backend_url: str | None = None,
) -> QuestionEvaluationResult:
    """Run an evaluation for a single benchmark question."""
    t0 = time.perf_counter()

    if backend_url:
        # Evaluate via HTTP API
        from frontend.api_client import submit_research
        resp = submit_research(backend_url, query=question.query, mock=mock)
    else:
        # Evaluate directly using the backend mock_data or LangGraph workflow
        if mock:
            from backend.mock_data import mock_research_response
            resp = mock_research_response(question.query)
            evidence = resp.get("evidence", [])
            resp["source_urls"] = [e["source_url"] for e in evidence if e.get("source_url")]
        else:
            from agent.graph import run_research_workflow
            from agent.llm_adapter import get_llm_adapter
            from agent.search_adapter import get_search_provider
            final_state = await run_research_workflow(
                query=question.query,
                llm=get_llm_adapter(),
                search_provider=get_search_provider(),
            )
            raw_ev = final_state.get("evidence", [])
            resp = {
                "session_id": final_state.get("session_id", "eval"),
                "query": question.query,
                "status": final_state.get("status", "done"),
                "subtasks": final_state.get("subtasks", []),
                "evidence": raw_ev,
                "source_urls": list(dict.fromkeys(e["source_url"] for e in raw_ev if e.get("source_url"))),
                "gaps": final_state.get("gaps", []),
                "contradictions": final_state.get("contradictions", []),
                "report_md": final_state.get("report_md", ""),
            }

    elapsed = time.perf_counter() - t0
    return evaluate_response(question, resp, elapsed)


async def run_benchmark_evaluation(
    mock: bool = True,
    output_path: Path | str = "eval/results.json",
) -> dict[str, Any]:
    """Run evaluation across all 10 questions in the benchmark dataset."""
    results: list[QuestionEvaluationResult] = []

    logger.info("Starting benchmark evaluation across %d questions (mock=%s)", len(BENCHMARK_DATASET), mock)

    for q in BENCHMARK_DATASET:
        res = await run_single_evaluation(q, mock=mock)
        results.append(res)

    # Compute aggregate statistics
    avg_score = sum(r.overall_score_pct for r in results) / len(results)
    avg_grounding = sum(r.factual_grounding_score for r in results) / len(results)
    avg_coverage = sum(r.coverage_score for r in results) / len(results)
    avg_citations = sum(r.citation_correctness_score for r in results) / len(results)
    avg_elapsed = sum(r.elapsed_seconds for r in results) / len(results)

    summary = {
        "dataset_size": len(results),
        "mode": "mock" if mock else "live",
        "average_overall_score_pct": round(avg_score, 1),
        "average_factual_grounding": round(avg_grounding, 3),
        "average_question_coverage": round(avg_coverage, 3),
        "average_citation_correctness": round(avg_citations, 3),
        "average_latency_seconds": round(avg_elapsed, 3),
        "results": [asdict(r) for r in results],
    }

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    logger.info("Benchmark evaluation completed. Summary saved to %s", out_file)

    return summary


def format_markdown_table(summary: dict[str, Any]) -> str:
    """Format evaluation results into a presentation-ready markdown table."""
    lines = [
        "| ID | Domain / Category | Question Preview | Status | Verified / Evid | Gaps | Score | Time |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in summary["results"]:
        q_short = r["query"][:35] + "…" if len(r["query"]) > 35 else r["query"]
        ev_str = f"{r['verified_evidence_count']}/{r['evidence_count']}"
        lines.append(
            f"| `{r['question_id']}` | {r['category']} | {q_short} | `{r['status']}` | {ev_str} | {r['gaps_count']} | **{r['overall_score_pct']}%** | {r['elapsed_seconds']}s |"
        )

    lines.append("")
    lines.append(f"**Mean Quality Score:** `{summary['average_overall_score_pct']}%`  •  **Mean Latency:** `{summary['average_latency_seconds']}s`")
    lines.append(f"**Factual Grounding:** `{round(summary['average_factual_grounding'] * 100, 1)}%`  •  **Citation Correctness:** `{round(summary['average_citation_correctness'] * 100, 1)}%`")
    return "\n".join(lines)
