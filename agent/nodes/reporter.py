"""
agent/nodes/reporter.py
Synthesizes a structured Markdown research report grounded in verified evidence with citations.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from agent.llm_adapter import LLMAdapter, get_llm_adapter
from agent.state import LABEL_SUPPORTED, ResearchState
from backend.config import settings

logger = logging.getLogger(__name__)

REPORTER_SYSTEM_PROMPT = (
    "You are a scientific research report writer. Generate a comprehensive Markdown "
    "research report answering the query based strictly on the provided verified evidence. "
    "Structure the report with:\n"
    "- # Research Report: {query}\n"
    "- ## Executive Summary\n"
    "- ## Key Findings (grounded in evidence with [1], [2] citations)\n"
    "- ## Identified Research Gaps\n"
    "- ## References (numbered table with Title and URL)\n"
    "Never hallucinate or invent citations outside the provided evidence."
)


from backend.url_validator import is_placeholder_url, validate_source_url

def _build_fallback_report(state: ResearchState) -> str:
    """Deterministic fallback report generator when LLM formatting is unavailable."""
    query = state.get("query", "Research Topic")
    session_id = state.get("session_id", "unknown")
    evidence = state.get("evidence", [])
    gaps = state.get("gaps", [])
    now_str = datetime.now(timezone.utc).isoformat()

    findings_lines: list[str] = []
    ref_rows: list[str] = []
    seen_sources: dict[str, int] = {}

    for chunk in evidence:
        url = (chunk.get("source_url") or "").strip()
        raw_title = (chunk.get("source_title") or "").strip() or url or "Document"
        key = url if url else f"title:{raw_title}:{chunk.get('id', '')}"

        if key not in seen_sources:
            ref_idx = len(seen_sources) + 1
            seen_sources[key] = ref_idx

            is_valid, norm_url = validate_source_url(url, allow_placeholder=False)
            if is_valid:
                display_title = raw_title
                display_url = norm_url
            elif is_placeholder_url(url) and url:
                display_title = f"[Demo Source] {raw_title}" if not raw_title.startswith("[Demo") else raw_title
                display_url = f"[Demo Data — {url}]"
            elif url:
                display_title = raw_title
                display_url = f"[Invalid URL: {url}]"
            else:
                display_title = raw_title
                display_url = "[No canonical URL provided]"

            ref_rows.append(f"| {ref_idx} | {display_title} | {display_url} |")

        idx = seen_sources[key]
        label = chunk.get("verification_label", "")
        icon = "✅" if label == LABEL_SUPPORTED else "⚠️"
        findings_lines.append(f"- {icon} {chunk.get('claim', '')} [{idx}]")

    findings_text = "\n".join(findings_lines) if findings_lines else "_No evidence gathered._"
    gaps_text = "\n".join(f"- {g}" for g in gaps) if gaps else "_No critical gaps identified._"
    ref_table = (
        "| # | Title | URL |\n|---|---|---|\n" + "\n".join(ref_rows)
        if ref_rows
        else "_No references available._"
    )

    return f"""# Research Report: {query}

*Session ID: `{session_id}`  •  Generated: {now_str}*

---

## Executive Summary
This report summarizes findings on **{query}** synthesised from verified evidence chunks.

---

## Key Findings
{findings_text}

---

## Research Gaps
{gaps_text}

---

## References
{ref_table}
"""


async def reporter_node(
    state: ResearchState,
    llm: LLMAdapter | None = None,
) -> dict[str, Any]:
    """Generate final Markdown report."""
    query = state.get("query", "")
    evidence = state.get("evidence", [])
    gaps = state.get("gaps", [])

    adapter = llm or get_llm_adapter()

    # Prepare evidence summary for prompt
    evidence_text = "\n".join(
        f"[{i+1}] Claim: {c.get('claim')} | Quote: {c.get('snippet')} | Source: {c.get('source_title')} ({c.get('source_url')})"
        for i, c in enumerate(evidence)
    ) or "No evidence chunks available."

    gaps_text = "\n".join(f"- {g}" for g in gaps) or "None."

    user_prompt = (
        f"Research Query: {query}\n\n"
        f"Verified Evidence Chunks:\n{evidence_text}\n\n"
        f"Research Gaps:\n{gaps_text}\n\n"
        "Generate the full Markdown research report now."
    )

    try:
        report_md = await adapter.chat(
            system=REPORTER_SYSTEM_PROMPT,
            user=user_prompt,
            expect_json=False,
            timeout=getattr(settings, "llm_timeout_s", 30.0),
        )
        if not report_md or "# " not in report_md:
            report_md = _build_fallback_report(state)
    except Exception as exc:
        logger.warning("Reporter LLM call failed (%s); using fallback report", exc)
        report_md = _build_fallback_report(state)

    logger.info("Reporter generated report for session %s (%d chars)", state.get("session_id", ""), len(report_md))
    return {
        "report_md": report_md,
        "status": "done",
    }
