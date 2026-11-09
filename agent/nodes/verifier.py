"""
agent/nodes/verifier.py
Verifies extracted claims against source snippets, assigning verification labels.
"""
from __future__ import annotations

import logging
from typing import Any

from agent.llm_adapter import LLMAdapter, get_llm_adapter, parse_json_response
from agent.state import (
    EvidenceChunk,
    LABEL_CONTRADICTED,
    LABEL_INSUFFICIENT,
    LABEL_SUPPORTED,
    ResearchState,
)
from backend.config import settings

logger = logging.getLogger(__name__)

VERIFIER_SYSTEM_PROMPT = (
    "You are an evidence verifier. Determine whether the snippet directly supports, "
    "contradicts, or is insufficient to confirm the claim. "
    "Return a JSON object with 'label' (one of: 'supported', 'contradicted', 'insufficient'), "
    "'reason' (one sentence justification), and 'quoted_sentence'."
)


async def verifier_node(
    state: ResearchState,
    llm: LLMAdapter | None = None,
) -> dict[str, Any]:
    """Verify evidence claims against verbatim snippet passages."""
    evidence = state.get("evidence", [])
    if not evidence:
        return {"evidence": [], "verified_count": 0}

    adapter = llm or get_llm_adapter()
    updated_chunks: list[EvidenceChunk] = []
    contradictions: list[dict[str, Any]] = []

    for chunk in evidence:
        # If already verified with a non-default reason, preserve it
        if chunk.get("verification_reason") and chunk.get("verification_label") != LABEL_INSUFFICIENT:
            updated_chunks.append(chunk)
            continue

        claim = chunk.get("claim", "")
        snippet = chunk.get("snippet", "")

        try:
            raw = await adapter.chat(
                system=VERIFIER_SYSTEM_PROMPT,
                user=f"Claim: {claim}\nSnippet: {snippet}",
                expect_json=True,
                timeout=getattr(settings, "llm_timeout_s", 30.0),
            )
            parsed = parse_json_response(raw, context="verifier")
            label_raw = str(parsed.get("label", "")).lower()
            if "support" in label_raw:
                label = LABEL_SUPPORTED
            elif "contradict" in label_raw:
                label = LABEL_CONTRADICTED
            else:
                label = LABEL_INSUFFICIENT

            reason = str(parsed.get("reason", "Verification complete."))
        except Exception as exc:
            logger.warning("Verification call failed for chunk %s: %s", chunk["id"], exc)
            # Default to insufficient if verification call fails
            label = LABEL_INSUFFICIENT
            reason = f"Verification failed: {exc}"

        updated_chunk: EvidenceChunk = {
            **chunk,
            "verification_label": label,
            "verification_reason": reason,
        }
        updated_chunks.append(updated_chunk)

        if label == LABEL_CONTRADICTED:
            contradictions.append({
                "chunk_id": chunk["id"],
                "claim": claim,
                "reason": reason,
            })

    # Count how many total chunks in state (with our updates) are verified
    verified_count = sum(1 for c in updated_chunks if c.get("verification_label") == LABEL_SUPPORTED)

    logger.info("Verifier: %d supported chunks out of %d total", verified_count, len(updated_chunks))
    update: dict[str, Any] = {
        "evidence": updated_chunks,
        "verified_count": verified_count,
    }
    if contradictions:
        update["contradictions"] = contradictions
    return update
