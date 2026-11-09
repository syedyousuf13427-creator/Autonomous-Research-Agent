"""
tests/test_evaluation.py
Automated tests verifying the benchmark evaluation framework and metrics calculation.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from eval.dataset import BENCHMARK_DATASET
from eval.evaluator import format_markdown_table, run_benchmark_evaluation, run_single_evaluation
from eval.rubric import evaluate_response


def test_benchmark_dataset_has_at_least_10_questions():
    """Verify that the benchmark dataset contains at least 10 diverse questions."""
    assert len(BENCHMARK_DATASET) >= 10
    categories = {q.category for q in BENCHMARK_DATASET}
    # Must span multiple domains
    assert len(categories) >= 5

    # Check that controversial and insufficient questions exist
    assert any(q.is_controversial for q in BENCHMARK_DATASET)
    assert any(q.expect_insufficient for q in BENCHMARK_DATASET)


@pytest.mark.asyncio
async def test_run_single_evaluation():
    """Verify scoring logic on a single benchmark question."""
    q = BENCHMARK_DATASET[0]
    result = await run_single_evaluation(q, mock=True)

    assert result.question_id == q.id
    assert result.status == "done"
    assert result.overall_score_pct >= 70.0
    assert result.factual_grounding_score > 0.0
    assert result.source_validity_score > 0.0
    assert result.citation_correctness_score > 0.0


@pytest.mark.asyncio
async def test_run_full_benchmark_and_save_results(tmp_path: Path):
    """Run evaluation across all 10 questions and verify metrics and JSON persistence."""
    out_file = tmp_path / "eval_results.json"
    summary = await run_benchmark_evaluation(mock=True, output_path=out_file)

    assert summary["dataset_size"] == len(BENCHMARK_DATASET)
    assert summary["average_overall_score_pct"] >= 75.0
    assert summary["average_factual_grounding"] > 0.5
    assert summary["average_citation_correctness"] > 0.5
    assert len(summary["results"]) == len(BENCHMARK_DATASET)

    # Verify JSON file was written and is valid JSON
    assert out_file.exists()
    loaded = json.loads(out_file.read_text(encoding="utf-8"))
    assert loaded["dataset_size"] == len(BENCHMARK_DATASET)

    # Verify markdown table generation
    md_table = format_markdown_table(summary)
    assert "| ID | Domain / Category |" in md_table
    assert "Mean Quality Score:" in md_table
