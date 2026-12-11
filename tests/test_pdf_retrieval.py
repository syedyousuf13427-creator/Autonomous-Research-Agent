"""Tests for query-focused retrieval over complete PDF text."""
from backend.pdf_processor import select_relevant_context


def test_retrieval_finds_relevant_passage_beyond_first_fifteen_thousand_chars():
    early = "Background material about unrelated history. " * 500
    target = (
        "The proposed safety evaluation uses randomized smoothing to certify "
        "robustness of pedestrian detection under bounded image perturbations."
    )
    text = early + "\n\n" + ("General discussion of unrelated methods. " * 20) + "\n\n" + target

    context = select_relevant_context(
        text,
        "How does randomized smoothing certify robustness for pedestrian detection?",
    )

    assert "randomized smoothing" in context.lower()
    assert "pedestrian detection" in context.lower()
    assert len(context) <= 15_000


def test_retrieval_preserves_source_order_after_ranking():
    text = (
        "A paragraph about neural networks and training.\n\n"
        "A paragraph about randomized smoothing certification.\n\n"
        "A paragraph about evaluation of randomized smoothing."
    )
    context = select_relevant_context(text, "randomized smoothing")
    assert context.index("certification") < context.index("evaluation")


def test_retrieval_handles_empty_inputs_and_generic_questions():
    assert select_relevant_context("", "anything") == ""
    assert select_relevant_context("Some text", "", max_chars=0) == ""
    context = select_relevant_context("First paragraph.\n\nSecond paragraph.", "Tell me about it")
    assert "First paragraph." in context
