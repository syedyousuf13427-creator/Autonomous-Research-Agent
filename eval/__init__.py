"""
eval/__init__.py
Reproducible evaluation framework for the Autonomous Research Agent.
"""
from eval.dataset import BENCHMARK_DATASET, EvalQuestion
from eval.evaluator import run_benchmark_evaluation, run_single_evaluation
from eval.rubric import QuestionEvaluationResult, evaluate_response

__all__ = [
    "BENCHMARK_DATASET",
    "EvalQuestion",
    "QuestionEvaluationResult",
    "evaluate_response",
    "run_benchmark_evaluation",
    "run_single_evaluation",
]
