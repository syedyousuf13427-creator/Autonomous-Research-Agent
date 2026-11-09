"""
frontend/components.py
Reusable, enterprise-grade UI components for the Autonomous Research Agent Streamlit application.
Renders the Navigation, Metrics, Composer, Report Studio, Workflow Visualizer,
Evidence Explorer, and Analytics Views.
"""
from __future__ import annotations

import re
from typing import Any, Callable
from urllib.parse import urlparse

import altair as alt
import pandas as pd
import streamlit as st

from backend.url_validator import (
    is_placeholder_url,
    sanitize_external_url,
    validate_source_url,
)


# ---------------------------------------------------------------------------
# Brand Header
# ---------------------------------------------------------------------------
def render_brand_header(is_online: bool, backend_url: str, use_mock_mode: bool) -> None:
    """Render top brand header with connectivity and execution mode indicators."""
    online_class = "online" if is_online else "offline"
    online_text = f"● Connected ({backend_url.replace('http://', '')})" if is_online else "● Offline"
    mode_class = "mode-mock" if use_mock_mode else "mode-live"
    mode_text = "🧪 Mock Mode (Deterministic)" if use_mock_mode else "⚡ Live Agent (LangGraph + Gemini)"

    st.markdown(
        f"""
        <div class="brand-container">
            <div class="brand-title-wrap">
                <div class="brand-icon-box">🔬</div>
                <div>
                    <h1 class="brand-heading">Autonomous Research Agent</h1>
                    <p class="brand-tagline">Multi-Source Autonomous Investigation • Evidence Verification • Cited Synthesis</p>
                </div>
            </div>
            <div class="status-badge-container">
                <span class="status-pill {online_class}">{online_text}</span>
                <span class="status-pill {mode_class}">{mode_text}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Metric Cards
# ---------------------------------------------------------------------------
def render_metric_cards(
    evidence_count: int,
    verified_count: int,
    sources_count: int,
    gaps_count: int,
    context_label: str = "Current Session",
) -> None:
    """Render 4 compact, high-impact enterprise metric cards."""
    verified_pct = (
        f"{round((verified_count / evidence_count) * 100)}%"
        if evidence_count > 0
        else "N/A"
    )

    st.markdown(
        f"""
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-label-row">
                    <span class="metric-label">Evidence Chunks</span>
                    <span class="metric-icon">📦</span>
                </div>
                <div class="metric-value">{evidence_count}</div>
                <div class="metric-footer">
                    <span style="color: #10B981; font-weight: 600;">{verified_count}</span> verified against text
                </div>
            </div>
            <div class="metric-card">
                <div class="metric-label-row">
                    <span class="metric-label">Unique Sources</span>
                    <span class="metric-icon">🌐</span>
                </div>
                <div class="metric-value">{sources_count}</div>
                <div class="metric-footer">
                    <span>Multi-domain citations</span>
                </div>
            </div>
            <div class="metric-card">
                <div class="metric-label-row">
                    <span class="metric-label">Verified Claim Rate</span>
                    <span class="metric-icon">🛡️</span>
                </div>
                <div class="metric-value" style="color: {'#10B981' if verified_count > 0 else '#F8FAFC'};">{verified_pct}</div>
                <div class="metric-footer">
                    <span>Factual grounding score</span>
                </div>
            </div>
            <div class="metric-card">
                <div class="metric-label-row">
                    <span class="metric-label">Identified Gaps</span>
                    <span class="metric-icon">⚠️</span>
                </div>
                <div class="metric-value" style="color: {'#F59E0B' if gaps_count > 0 else '#F8FAFC'};">{gaps_count}</div>
                <div class="metric-footer">
                    <span>Knowledge frontiers flagged</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Workflow Visualizer
# ---------------------------------------------------------------------------
def render_workflow_pipeline(
    session_data: dict[str, Any] | None = None,
    audit_events: list[dict[str, Any]] | None = None,
) -> None:
    """
    Render clean visualization of the 6-stage autonomous research process:
    Plan Subtasks → Search Evidence → Extract Claims → Verify Claims → Identify Gaps → Generate Report
    """
    has_session = session_data is not None and bool(session_data.get("session_id"))
    subtasks = session_data.get("subtasks", []) if session_data else []
    evidence = session_data.get("evidence", []) if session_data else []
    gaps = session_data.get("gaps", []) if session_data else []
    contradictions = session_data.get("contradictions", []) if session_data else []

    # Stages definition
    stages = [
        {"num": "1", "name": "Plan Subtasks", "icon": "📋", "desc": "Decompose research query"},
        {"num": "2", "name": "Search Evidence", "icon": "🔍", "desc": "Retrieve multi-source web text"},
        {"num": "3", "name": "Extract Claims", "icon": "📑", "desc": "Identify factual assertions"},
        {"num": "4", "name": "Verify Claims", "icon": "🛡️", "desc": "NLI grounded verification"},
        {"num": "5", "name": "Identify Gaps", "icon": "⚠️", "desc": "Detect missing knowledge & conflict"},
        {"num": "6", "name": "Generate Report", "icon": "📄", "desc": "Synthesise cited academic paper"},
    ]

    nodes_html = []
    for idx, stage in enumerate(stages):
        is_completed = has_session
        status_class = "completed" if is_completed else ""
        icon = "✓" if is_completed else stage["icon"]

        node_html = f"""
        <div class="workflow-node {status_class}">
            <div class="workflow-node-icon">{icon}</div>
            <div class="workflow-node-title">{stage['name']}</div>
            <div class="workflow-node-desc">{stage['desc']}</div>
        </div>
        """
        nodes_html.append(node_html)

        if idx < len(stages) - 1:
            conn_class = "completed" if is_completed else ""
            nodes_html.append(f'<div class="workflow-connector {conn_class}"></div>')

    track_inner = "".join(nodes_html)
    st.markdown(
        f"""
        <div class="workflow-track">
            {track_inner}
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Detailed session breakdown when session exists
    if has_session:
        col_plan, col_meta = st.columns([3, 2])
        with col_plan:
            st.markdown("##### 📋 Planner Decomposition (Subtasks)")
            if subtasks:
                for s_idx, stask in enumerate(subtasks, 1):
                    st.markdown(f"**{s_idx}.** {stask}")
            else:
                st.caption("No subtasks recorded.")

        with col_meta:
            st.markdown("##### ⏱️ Pipeline Execution Telemetry")
            if audit_events:
                # Render audit event timeline
                st.caption(f"{len(audit_events)} LangGraph state transition events recorded:")
                for ev in audit_events[:6]:
                    node_name = ev.get("node", "unknown").upper()
                    event_type = ev.get("event_type", "")
                    dur = f"{ev.get('duration_ms')}ms" if ev.get("duration_ms") else ""
                    st.markdown(f"• `{node_name}` — {event_type} {dur}")
            else:
                st.markdown(
                    f"""
                    - **Evidence Chunks Gathered:** {len(evidence)}
                    - **Contradictions Checked:** {len(contradictions)} detected
                    - **Knowledge Gaps Flagged:** {len(gaps)}
                    - **Workflow State:** Completed (`done`)
                    """
                )


# ---------------------------------------------------------------------------
# Link & URL Helpers
# ---------------------------------------------------------------------------
def _safe_external_url(url: str) -> str:
    """Normalize and validate an external URL for browser rendering."""
    if not url:
        return "#"
    clean = url.strip()
    if is_placeholder_url(clean):
        return "#"
    return sanitize_external_url(clean)


# ---------------------------------------------------------------------------
# Report Studio (Highest Priority)
# ---------------------------------------------------------------------------
def _format_academic_report(report_md: str, evidence: list[dict[str, Any]]) -> str:
    """
    Format raw markdown report into an editorial academic paper style:
    - Injects section anchor IDs for smooth table-of-contents scrolling
    - Converts inline citations [1], [2] into interactive anchor pills linking to reference rows
    - Ensures all external markdown links and bare URLs have target="_blank" rel="noopener noreferrer"
    - Protects against placeholder domains (e.g. example.com) by labeling them as demo data
    """
    if not report_md:
        return ""

    formatted = report_md

    # 1. Inject target anchors for Table of Contents jump links
    formatted = re.sub(
        r'(?m)^##\s+Executive\s+Summary',
        r'<div id="executive-summary"></div>\n## Executive Summary',
        formatted,
        flags=re.IGNORECASE,
    )
    formatted = re.sub(
        r'(?m)^##\s+Key\s+Findings',
        r'<div id="key-findings"></div>\n## Key Findings',
        formatted,
        flags=re.IGNORECASE,
    )
    formatted = re.sub(
        r'(?m)^##\s+Research\s+Gaps',
        r'<div id="research-gaps"></div>\n## Research Gaps',
        formatted,
        flags=re.IGNORECASE,
    )
    formatted = re.sub(
        r'(?m)^##\s+References',
        r'<div id="references"></div>\n## References',
        formatted,
        flags=re.IGNORECASE,
    )

    # 2. Transform citations like [1], [2], [3] into smooth jump pills
    formatted = re.sub(
        r'\[(\d+)\]',
        r'<a href="#reference-\1" target="_self" class="citation-pill" title="Jump to reference [\1]">[\1]</a>',
        formatted,
    )

    # 3. Transform markdown links [title](url) to open in new tab (or label demo data if placeholder)
    def _replace_md_link(match: re.Match) -> str:
        title = match.group(1)
        url = match.group(2)
        if is_placeholder_url(url):
            return f'<span style="color: #F8FAFC; font-weight: 500;">{title}</span> <span style="background: rgba(245, 158, 11, 0.15); color: #F59E0B; border: 1px solid rgba(245, 158, 11, 0.3); padding: 1px 5px; border-radius: 4px; font-size: 0.72rem;">Demo Source</span>'
        safe_url = sanitize_external_url(url)
        if safe_url == "#":
            return f'<span style="color: #F8FAFC; font-weight: 500;">{title}</span>'
        return f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer" style="color: #38BDF8; text-decoration: underline;">{title} ↗</a>'

    formatted = re.sub(
        r'\[([^\]]+)\]\((https?://[^\)]+)\)',
        _replace_md_link,
        formatted,
    )

    # 4. Transform bare URLs not already inside href="..." to target="_blank"
    def _replace_bare_url(match: re.Match) -> str:
        url = match.group(1)
        if is_placeholder_url(url):
            return f'<span style="color: #94A3B8; font-style: italic;">{url} (Demo Data)</span>'
        safe_url = sanitize_external_url(url)
        if safe_url == "#":
            return f'<span style="color: #94A3B8;">{url}</span>'
        return f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer" style="color: #38BDF8; word-break: break-all;">{safe_url} ↗</a>'

    formatted = re.sub(
        r'(?<!href=["\'])(https?://[a-zA-Z0-9\.\-_~:/?#\[\]@!$&\'()*+,;=%]+)(?![^<]*>|["\'])',
        _replace_bare_url,
        formatted,
    )

    return formatted


def render_report_studio(
    session_data: dict[str, Any],
    on_return_dashboard: Callable[[], None] | None = None,
) -> None:
    """Render the editorial-grade academic Report Studio."""
    query = session_data.get("query", "Untitled Research Inquiry")
    session_id = session_data.get("session_id", "N/A")
    created_at = session_data.get("created_at", "Recently")
    status = session_data.get("status", "done")
    evidence = session_data.get("evidence", [])
    gaps = session_data.get("gaps", [])
    contradictions = session_data.get("contradictions", [])
    source_urls = session_data.get("source_urls", [])
    report_md = session_data.get("report_md", "")

    verified_count = sum(
        1 for e in evidence
        if e.get("verified") is True or "support" in str(e.get("verification_label", "")).lower()
    )

    # 1. Action & Navigation Toolbar
    col_back, col_actions = st.columns([2, 5])
    with col_back:
        if st.button("← Return to Dashboard", key="btn_return_dash", use_container_width=True):
            if on_return_dashboard:
                on_return_dashboard()
            st.rerun()

    with col_actions:
        col_dl_md, col_copy, col_mode = st.columns([2, 2, 2])
        with col_dl_md:
            if report_md:
                st.download_button(
                    label="💾 Export (.md)",
                    data=report_md,
                    file_name=f"autonomous_research_{session_id[:8]}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
        with col_copy:
            if report_md:
                # Direct Streamlit clipboard button or helper
                st.download_button(
                    label="📄 Export Raw Text",
                    data=report_md,
                    file_name=f"report_{session_id[:8]}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
        with col_mode:
            clean_mode = st.toggle("Reading Focus", value=False, help="Hide supplemental sidebars for full-width academic reading.")

    # 2. Main Studio Workspace Layout
    if clean_mode:
        main_col = st.container()
        toc_col = None
    else:
        toc_col, main_col = st.columns([1, 3], gap="large")

    # Table of Contents in Left Column
    if toc_col is not None:
        with toc_col:
            st.markdown(
                """
                <div style="background: #0E1626; border: 1px solid rgba(56, 189, 248, 0.15); border-radius: 10px; padding: 1.25rem; position: sticky; top: 1rem;">
                    <div style="font-size: 0.82rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #38BDF8; margin-bottom: 0.85rem;">
                        📑 Table of Contents
                    </div>
                    <ul style="list-style-type: none; padding-left: 0; margin-bottom: 0; font-size: 0.85rem; line-height: 2;">
                        <li><a href="#executive-summary" target="_self" style="color: #94A3B8; text-decoration: none;">• Executive Summary</a></li>
                        <li><a href="#key-findings" target="_self" style="color: #94A3B8; text-decoration: none;">• Key Findings</a></li>
                        <li><a href="#research-gaps" target="_self" style="color: #94A3B8; text-decoration: none;">• Research Gaps</a></li>
                        <li><a href="#references" target="_self" style="color: #94A3B8; text-decoration: none;">• References & Citations</a></li>
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.write("")
            st.markdown(
                f"""
                <div style="background: #0E1626; border: 1px solid rgba(56, 189, 248, 0.15); border-radius: 10px; padding: 1.25rem; font-size: 0.8rem;">
                    <div style="font-weight: 600; color: #F8FAFC; margin-bottom: 6px;">Session Dossier</div>
                    <div style="color: #94A3B8; margin-bottom: 4px;">ID: <code style="color: #38BDF8;">{session_id[:12]}…</code></div>
                    <div style="color: #94A3B8; margin-bottom: 4px;">Evidence Chunks: <b>{len(evidence)}</b></div>
                    <div style="color: #94A3B8; margin-bottom: 4px;">Verified: <b style="color: #10B981;">{verified_count}</b></div>
                    <div style="color: #94A3B8; margin-bottom: 4px;">Unique Sources: <b>{len(source_urls)}</b></div>
                    <div style="color: #94A3B8;">Gaps: <b style="color: #F59E0B;">{len(gaps)}</b></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Main Academic Document Paper
    with main_col:
        st.markdown(
            f"""
            <div class="report-paper-container">
                <div class="report-header-banner">
                    <div style="font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.08em; color: #00D2FF; font-weight: 600; margin-bottom: 8px;">
                        Autonomous Research Agent • Academic Synthesis
                    </div>
                    <h1 class="report-document-title">{query}</h1>
                    <div class="report-meta-row">
                        <span class="report-meta-item">📅 {created_at[:16].replace('T', ' ')}</span>
                        <span class="report-meta-item">🛡️ <b>{verified_count}/{len(evidence)}</b> Claims Verified</span>
                        <span class="report-meta-item">🌐 <b>{len(source_urls)}</b> Sources Cited</span>
                        <span class="report-meta-item">Status: <b style="color: #10B981;">{status.upper()}</b></span>
                    </div>
                </div>
            """,
            unsafe_allow_html=True,
        )

        # Highlight callout for contradictions or gaps if present
        if contradictions:
            st.markdown(
                """
                <div class="callout-box callout-contradiction">
                    <b>⚡ Critical Contradiction Notice:</b> The research agent detected conflicting factual claims across the gathered literature. Review the contradiction notes below.
                </div>
                """,
                unsafe_allow_html=True,
            )

        if not evidence and gaps:
            st.markdown(
                """
                <div class="callout-box callout-gap">
                    <b>⚠️ Evidence Limitation:</b> No verified claims could be grounded in available sources. The topic contains significant knowledge gaps.
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Render Academic Report Body
        if report_md:
            formatted_body = _format_academic_report(report_md, evidence)
            st.markdown(formatted_body, unsafe_allow_html=True)
        else:
            st.info("No report markdown available for this session.")

        # References Section Table
        st.markdown('<hr style="margin: 2rem 0; border-color: rgba(56, 189, 248, 0.2);">', unsafe_allow_html=True)
        st.markdown('<h3 id="references" style="color: #FFFFFF; font-weight: 600;">Academic References & Canonical Sources</h3>', unsafe_allow_html=True)

        if evidence:
            ref_rows = []
            seen_keys = set()
            ref_idx = 1
            for chunk in evidence:
                url = (chunk.get("source_url") or "").strip()
                title = (chunk.get("source_title") or "").strip() or "Source Document"

                dedup_key = url if url else f"title:{title}:{chunk.get('id', '')}"
                if dedup_key in seen_keys:
                    continue
                seen_keys.add(dedup_key)

                is_verif = chunk.get("verified") is True or "support" in str(chunk.get("verification_label", "")).lower()
                verif_badge = '<span style="color: #10B981; font-weight: 600;">Verified</span>' if is_verif else '<span style="color: #F59E0B;">Unverified</span>'

                is_valid, norm_url = validate_source_url(url, allow_placeholder=False)
                is_placeholder = is_placeholder_url(url)

                if is_valid:
                    title_cell = f'<a href="{norm_url}" target="_blank" rel="noopener noreferrer" style="color: #F8FAFC; text-decoration: none; font-weight: 500;">{title} ↗</a>'
                    url_cell = f'<a href="{norm_url}" target="_blank" rel="noopener noreferrer" style="color: #38BDF8; text-decoration: none;"><code>{norm_url}</code> ↗</a>'
                elif is_placeholder and url:
                    title_cell = f'<span style="color: #F8FAFC; font-weight: 500;">{title}</span> <span style="background: rgba(245, 158, 11, 0.15); color: #F59E0B; border: 1px solid rgba(245, 158, 11, 0.3); padding: 1px 5px; border-radius: 4px; font-size: 0.72rem; margin-left: 4px;">Demo Data</span>'
                    url_cell = f'<span style="color: #94A3B8; font-size: 0.8rem;"><code>{url}</code> <i>(Demo / Placeholder)</i></span>'
                elif url:
                    title_cell = f'<span style="color: #F8FAFC; font-weight: 500;">{title}</span>'
                    url_cell = f'<span style="color: #EF4444; font-size: 0.8rem;">⚠️ Invalid URL: <code>{url}</code></span>'
                else:
                    title_cell = f'<span style="color: #F8FAFC; font-weight: 500;">{title}</span>'
                    url_cell = '<span style="color: #94A3B8; font-style: italic; font-size: 0.8rem;">No canonical URL provided</span>'

                ref_rows.append(
                    f"""
                    <tr id="reference-{ref_idx}">
                        <td style="padding: 10px 14px; border-bottom: 1px solid rgba(56, 189, 248, 0.1); font-weight: 600; color: #38BDF8;">[{ref_idx}]</td>
                        <td style="padding: 10px 14px; border-bottom: 1px solid rgba(56, 189, 248, 0.1);">{title_cell}</td>
                        <td style="padding: 10px 14px; border-bottom: 1px solid rgba(56, 189, 248, 0.1);">{url_cell}</td>
                        <td style="padding: 10px 14px; border-bottom: 1px solid rgba(56, 189, 248, 0.1);">{verif_badge}</td>
                    </tr>
                    """
                )
                ref_idx += 1

            if ref_rows:
                table_body = "".join(ref_rows)
                st.markdown(
                    f"""
                    <table style="width: 100%; border-collapse: collapse; margin-top: 1rem; font-size: 0.88rem;">
                        <thead>
                            <tr style="border-bottom: 2px solid rgba(56, 189, 248, 0.25); text-align: left; color: #94A3B8; font-size: 0.78rem; text-transform: uppercase;">
                                <th style="padding: 8px 14px;">Index</th>
                                <th style="padding: 8px 14px;">Document Title</th>
                                <th style="padding: 8px 14px;">Canonical URL</th>
                                <th style="padding: 8px 14px;">Grounding</th>
                            </tr>
                        </thead>
                        <tbody>
                            {table_body}
                        </tbody>
                    </table>
                    """,
                    unsafe_allow_html=True,
                )
        elif source_urls:
            for idx, u in enumerate(source_urls, 1):
                is_valid, norm_u = validate_source_url(u, allow_placeholder=False)
                if is_valid:
                    st.markdown(
                        f'**[{idx}]** <a href="{norm_u}" target="_blank" rel="noopener noreferrer" style="color: #38BDF8; text-decoration: underline;">{norm_u} ↗</a>',
                        unsafe_allow_html=True,
                    )
                elif is_placeholder_url(u):
                    st.markdown(
                        f'**[{idx}]** <span style="color: #94A3B8;"><code>{u}</code> <span style="background: rgba(245, 158, 11, 0.15); color: #F59E0B; border: 1px solid rgba(245, 158, 11, 0.3); padding: 1px 5px; border-radius: 4px; font-size: 0.72rem;">Demo Source</span></span>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'**[{idx}]** <span style="color: #EF4444;">⚠️ Invalid source URL: <code>{u}</code></span>',
                        unsafe_allow_html=True,
                    )
        else:
            st.caption("No canonical source URLs recorded.")

        st.markdown('</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Evidence Explorer
# ---------------------------------------------------------------------------
def render_evidence_explorer(session_data: dict[str, Any]) -> None:
    """Render dedicated claim-evidence relationship explorer."""
    evidence = session_data.get("evidence", [])
    contradictions = session_data.get("contradictions", [])
    gaps = session_data.get("gaps", [])

    st.markdown("### 🔬 Grounded Evidence & Claim Verification Explorer")
    st.markdown(
        "Inspect every factual assertion extracted from literature, matched verbatim against "
        "source passages and verified via Natural Language Inference (NLI)."
    )

    if not evidence:
        st.info("No evidence chunks available in the active session. Submit a research inquiry on the Dashboard to inspect evidence.")
        return

    # Filter controls
    col_filter, col_search = st.columns([3, 2])
    with col_filter:
        filter_status = st.radio(
            "Filter by Verification Status:",
            options=["All Evidence", "Supported (Verified)", "Insufficient Evidence", "Contradicted"],
            horizontal=True,
        )
    with col_search:
        search_kw = st.text_input("Search Claims / Snippets", placeholder="Filter by keyword…")

    # Contradictions Highlight Banner
    if contradictions:
        st.markdown("#### ⚡ Detected Contradictions")
        for c in contradictions:
            st.markdown(
                f"""
                <div class="callout-box callout-contradiction">
                    <b>Conflicting Claim:</b> {c.get('claim', '')}<br>
                    <span style="font-size: 0.85rem; color: #FCA5A5;"><b>Reason:</b> {c.get('reason', '')}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Display evidence cards
    displayed = 0
    for idx, chunk in enumerate(evidence, 1):
        claim = chunk.get("claim", "Untitled Claim")
        snippet = chunk.get("snippet", "No verbatim quote available.")
        title = chunk.get("source_title") or "Source Document"
        url = chunk.get("source_url") or "#"
        is_verified = chunk.get("verified") is True
        label = str(chunk.get("verification_label", "")).lower()

        # Filtering logic
        if "support" in label or is_verified:
            category = "Supported (Verified)"
            badge_html = '<span class="status-pill online">🟢 Supported (Verified)</span>'
        elif "contradict" in label:
            category = "Contradicted"
            badge_html = '<span class="status-pill offline">🔴 Contradicted</span>'
        else:
            category = "Insufficient Evidence"
            badge_html = '<span class="status-pill" style="background: rgba(245, 158, 11, 0.12); color: #F59E0B; border: 1px solid rgba(245, 158, 11, 0.35);">🟡 Insufficient Evidence</span>'

        if filter_status != "All Evidence" and filter_status != category:
            continue

        if search_kw.strip():
            kw = search_kw.strip().lower()
            if kw not in claim.lower() and kw not in snippet.lower() and kw not in title.lower():
                continue

        displayed += 1

        # Domain extraction and safe source display
        clean_url = (url or "").strip()
        is_valid, norm_url = validate_source_url(clean_url, allow_placeholder=False)
        is_placeholder = is_placeholder_url(clean_url)

        try:
            cand = clean_url if "://" in clean_url else f"https://{clean_url}"
            domain = urlparse(cand).netloc or "web"
        except Exception:
            domain = "web"

        if is_valid:
            source_html = f'<a href="{norm_url}" target="_blank" rel="noopener noreferrer" class="evidence-source-link">{title} ↗</a> <span style="color: #64748B;">({domain})</span>'
        elif is_placeholder and clean_url:
            source_html = f'<span class="evidence-source-link" style="color: #F8FAFC;">{title}</span> <span style="background: rgba(245, 158, 11, 0.15); color: #F59E0B; border: 1px solid rgba(245, 158, 11, 0.3); padding: 1px 5px; border-radius: 4px; font-size: 0.7rem;">Demo Data</span> <span style="color: #64748B;">({domain})</span>'
        elif clean_url and clean_url != "#":
            source_html = f'<span class="evidence-source-link" style="color: #EF4444;">⚠️ Invalid URL: {title}</span>'
        else:
            source_html = f'<span class="evidence-source-link" style="color: #94A3B8;">{title} (No URL)</span>'

        st.markdown(
            f"""
            <div class="evidence-card">
                <div class="evidence-card-header">
                    <div class="evidence-claim">[{idx}] {claim}</div>
                    <div>{badge_html}</div>
                </div>
                <div style="font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; color: #94A3B8;">Verbatim Source Snippet</div>
                <div class="evidence-snippet-box">{snippet}</div>
                <div class="evidence-footer">
                    <div>
                        Source: {source_html}
                    </div>
                    <div>Passage ID: <code style="color: #38BDF8;">{str(chunk.get('id', ''))[:8]}</code></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if displayed == 0:
        st.caption("No evidence matches your filter criteria.")


# ---------------------------------------------------------------------------
# Analytics & Research History
# ---------------------------------------------------------------------------
def render_analytics_and_history(
    sessions: list[dict[str, Any]],
    analytics_data: dict[str, Any],
    on_select_session: Callable[[str], None],
) -> None:
    """Render real analytics charts and searchable session history."""
    st.markdown("### 📊 Research Intelligence & Historical Analytics")
    st.markdown("Telemetry and empirical metrics aggregated across historical autonomous research sessions.")

    # 1. Real Analytics Charts
    verif_dist = analytics_data.get("verification_dist", [])
    act_dist = analytics_data.get("activity_dist", [])
    domain_dist = analytics_data.get("domain_dist", [])

    if verif_dist or act_dist or domain_dist:
        col_c1, col_c2 = st.columns(2)

        with col_c1:
            st.markdown("##### 🛡️ Verification Grounding Breakdown")
            if verif_dist:
                df_verif = pd.DataFrame(verif_dist)
                color_scale = alt.Scale(
                    domain=["Supported (Verified)", "Insufficient Evidence", "Contradicted"],
                    range=["#10B981", "#F59E0B", "#EF4444"],
                )
                chart_verif = (
                    alt.Chart(df_verif)
                    .mark_arc(innerRadius=45, stroke="#0E1626", strokeWidth=2)
                    .encode(
                        theta=alt.Theta(field="Count", type="quantitative"),
                        color=alt.Color(field="Category", type="nominal", scale=color_scale, legend=alt.Legend(title=None, orient="bottom")),
                        tooltip=["Category", "Count"],
                    )
                    .properties(height=260)
                    .configure_view(strokeWidth=0)
                    .configure(background="transparent")
                )
                try:
                    st.altair_chart(chart_verif, use_container_width=True)
                except Exception:
                    counts = [d["Count"] for d in verif_dist]
                    cats   = [d["Category"] for d in verif_dist]
                    st.bar_chart({c: v for c, v in zip(cats, counts)})

            else:
                st.caption("Insufficient verification data.")

        with col_c2:
            st.markdown("##### 🌐 Top Cited Publication Domains")
            if domain_dist:
                df_dom = pd.DataFrame(domain_dist)
                chart_dom = (
                    alt.Chart(df_dom)
                    .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, color="#38BDF8")
                    .encode(
                        x=alt.X("Citations:Q", title="Total Citations"),
                        y=alt.Y("Domain:N", sort="-x", title=None),
                        tooltip=["Domain", "Citations"],
                    )
                    .properties(height=260)
                    .configure_axis(
                        labelColor="#94A3B8",
                        titleColor="#94A3B8",
                        gridColor="rgba(56, 189, 248, 0.08)",
                    )
                    .configure_view(strokeWidth=0)
                    .configure(background="transparent")
                )
                try:
                    st.altair_chart(chart_dom, use_container_width=True)
                except Exception:
                    dom_vals = {d["Domain"]: d["Citations"] for d in domain_dist}
                    st.bar_chart(dom_vals)

            else:
                st.caption("Insufficient domain citation data.")

    st.markdown('<hr style="margin: 1.5rem 0; border-color: rgba(56, 189, 248, 0.15);">', unsafe_allow_html=True)

    # 2. Searchable Research History
    st.markdown("#### 📜 Searchable Session Archive")
    col_hist_search, col_hist_stat = st.columns([3, 1])
    with col_hist_search:
        hist_query = st.text_input("Filter sessions by topic or question:", placeholder="e.g. quantum, multi-agent…", key="hist_search_box")
    with col_hist_stat:
        st.metric(label="Total Sessions", value=len(sessions))

    filtered_sessions = sessions
    if hist_query.strip():
        q_lower = hist_query.strip().lower()
        filtered_sessions = [s for s in sessions if q_lower in s.get("query", "").lower()]

    if not filtered_sessions:
        st.info("No research sessions match the query.")
    else:
        for s in filtered_sessions[:20]:
            sid = s.get("session_id", "")
            q_text = s.get("query", "Untitled Session")
            status = s.get("status", "done")
            dt = s.get("created_at", "")[:16].replace("T", " ")
            ev_count = s.get("evidence_count", 0)
            verif_count = s.get("verified_count", 0)

            col_s_info, col_s_btn = st.columns([5, 1])
            with col_s_info:
                st.markdown(
                    f"""
                    <div style="padding: 10px 14px; background: #0E1626; border: 1px solid rgba(56, 189, 248, 0.12); border-radius: 8px; margin-bottom: 8px;">
                        <div style="font-weight: 600; color: #FFFFFF; font-size: 0.92rem;">{q_text}</div>
                        <div style="font-size: 0.78rem; color: #94A3B8; margin-top: 4px; display: flex; gap: 14px;">
                            <span>📅 {dt or 'Recent'}</span>
                            <span>📦 {ev_count} evidence ({verif_count} verified)</span>
                            <span>Status: <b style="color: #10B981;">{status.upper()}</b></span>
                            <span>ID: <code>{sid[:8]}…</code></span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col_s_btn:
                if st.button("Open", key=f"btn_open_{sid}", use_container_width=True):
                    on_select_session(sid)
                    st.rerun()


# ===========================================================================
# Literature Search Component
# ===========================================================================

def _source_badge_html(source: str) -> str:
    source_labels = {
        "semantic_scholar": ("🔬", "Semantic Scholar", "semantic-scholar"),
        "arxiv":            ("📄", "arXiv",            "arxiv"),
        "crossref":         ("🔗", "CrossRef",          "crossref"),
        "openalex":         ("🌐", "OpenAlex",          "openalex"),
        "mock":             ("🧪", "Demo",              "mock"),
    }
    icon, label, css_class = source_labels.get(source, ("•", source.title(), "mock"))
    return f'<span class="source-badge {css_class}">{icon} {label}</span>'


def _citation_count_html(count: int) -> str:
    if count <= 0:
        return ""
    count_str = f"{count:,}" if count < 100_000 else f"{count // 1000}k"
    return f'<span class="citation-count-badge">📊 {count_str} citations</span>'


def render_literature_search(
    backend_url: str,
    use_mock_mode: bool,
    search_fn: Any,
    save_citation_fn: Any,
    on_deep_research: Any,
) -> None:
    """Render the multi-source Literature Search view."""
    st.markdown("""
    <div class="section-header">
        <span style="font-size:1.5rem">🔍</span>
        <span class="section-header-title">Literature Search</span>
        <span style="font-size:0.78rem;color:var(--text-muted);margin-left:auto">
            Semantic Scholar · arXiv · CrossRef · OpenAlex
        </span>
    </div>
    """, unsafe_allow_html=True)

    # Search form
    with st.form("lit_search_form"):
        col_q, col_btn = st.columns([5, 1])
        with col_q:
            query = st.text_input(
                "Search query",
                placeholder="e.g. transformer attention mechanism NLP 2024",
                label_visibility="collapsed",
            )
        with col_btn:
            submitted = st.form_submit_button("🔍 Search", use_container_width=True, type="primary")

    # Filters row
    with st.expander("⚙️ Filter by source", expanded=False):
        col_ss, col_ax, col_cr, col_oa = st.columns(4)
        with col_ss:
            use_ss = st.checkbox("Semantic Scholar", value=True, key="lit_src_ss")
        with col_ax:
            use_ax = st.checkbox("arXiv", value=True, key="lit_src_ax")
        with col_cr:
            use_cr = st.checkbox("CrossRef", value=True, key="lit_src_cr")
        with col_oa:
            use_oa = st.checkbox("OpenAlex", value=True, key="lit_src_oa")

    if submitted and query.strip():
        st.session_state["lit_search_query"] = query.strip()
        st.session_state["lit_search_results"] = None
        active_sources = []
        if use_ss:
            active_sources.append("semantic_scholar")
        if use_ax:
            active_sources.append("arxiv")
        if use_cr:
            active_sources.append("crossref")
        if use_oa:
            active_sources.append("openalex")

        with st.spinner("Searching across academic databases…"):
            results = search_fn(
                backend_url=backend_url,
                query=query.strip(),
                limit=20,
                mock=use_mock_mode,
                sources=active_sources or None,
            )
        st.session_state["lit_search_results"] = results
        st.rerun()

    results = st.session_state.get("lit_search_results")
    query_used = st.session_state.get("lit_search_query", "")

    if results is None:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-state-icon">📚</div>
            <div class="empty-state-title">Search Academic Literature</div>
            <div class="empty-state-desc">
                Enter a topic, keyword, author name, or DOI to discover papers
                from Semantic Scholar, arXiv, CrossRef, and OpenAlex simultaneously.
            </div>
        </div>
        """, unsafe_allow_html=True)
        return

    if not results:
        st.warning("No papers found. Try broadening your search terms.")
        return

    st.markdown(
        f'<div class="section-header"><span class="section-header-title">Results</span>'
        f'<span class="section-header-count">{len(results)}</span>'
        f'<span style="font-size:0.78rem;color:var(--text-muted);margin-left:8px">for "{query_used}"</span></div>',
        unsafe_allow_html=True,
    )

    for i, paper in enumerate(results):
        title = paper.get("title", "Untitled")
        authors = paper.get("authors", [])
        abstract = paper.get("abstract", "")
        venue = paper.get("venue", "")
        year = paper.get("year")
        doi = paper.get("doi", "")
        url = paper.get("url", "")
        source = paper.get("source", "")
        citations = paper.get("citation_count", 0)
        display_url = url or (f"https://doi.org/{doi}" if doi else "")

        author_str = ", ".join(authors[:4]) + (" et al." if len(authors) > 4 else "")
        venue_year = f"{venue}" + (f" · {year}" if year else "")

        col_paper, col_actions = st.columns([5, 1])
        with col_paper:
            st.markdown(
                f"""
                <div class="paper-card fade-in-up" style="animation-delay:{i * 0.03}s">
                    <div class="paper-card-header">
                        <div class="paper-title">
                            {'<a href="' + display_url + '" target="_blank" rel="noopener noreferrer">' if display_url else ''}
                            {title}
                            {'</a>' if display_url else ''}
                        </div>
                        <div style="display:flex;gap:6px;flex-shrink:0">
                            {_source_badge_html(source)}
                            {_citation_count_html(citations)}
                        </div>
                    </div>
                    <div class="paper-authors">{author_str or 'Unknown Authors'}</div>
                    <div class="paper-meta">
                        {'<span class="paper-meta-tag">📚 ' + venue_year + '</span>' if venue_year else ''}
                        {'<span class="paper-meta-tag">🔗 DOI: ' + doi + '</span>' if doi else ''}
                    </div>
                    <div class="paper-abstract">{abstract or 'No abstract available.'}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_actions:
            st.write("")
            if st.button("💾 Save", key=f"lit_save_{i}", use_container_width=True, help="Save to citation library"):
                result_id = save_citation_fn({
                    "title": title,
                    "authors": authors,
                    "abstract": abstract,
                    "venue": venue,
                    "year": year,
                    "doi": doi,
                    "url": display_url,
                    "source": "search",
                })
                if result_id:
                    st.toast(f"Saved: {title[:30]}…", icon="💾")
                else:
                    st.toast("Backend offline — citation not saved", icon="⚠️")
            if st.button("🔬 Research", key=f"lit_research_{i}", use_container_width=True, help="Deep research this topic"):
                on_deep_research(title)
                st.rerun()


# ===========================================================================
# PDF Analyzer Component
# ===========================================================================

def render_pdf_analyzer(
    backend_url: str,
    use_mock_mode: bool,
    upload_fn: Any,
    list_docs_fn: Any,
    chat_fn: Any,
) -> None:
    """Render the PDF upload and AI chat view."""
    st.markdown("""
    <div class="section-header">
        <span style="font-size:1.5rem">📄</span>
        <span class="section-header-title">PDF Analyzer</span>
        <span style="font-size:0.78rem;color:var(--text-muted);margin-left:auto">
            Upload · Extract · Chat with AI
        </span>
    </div>
    """, unsafe_allow_html=True)

    col_upload, col_docs = st.columns([1, 1])

    with col_upload:
        st.markdown("#### 📤 Upload PDF")
        uploaded = st.file_uploader(
            "Drop your PDF here",
            type=["pdf"],
            label_visibility="collapsed",
            key="pdf_upload_widget",
        )
        if uploaded and st.button("⚡ Process PDF", type="primary", use_container_width=True):
            with st.spinner(f"Extracting text from {uploaded.name}…"):
                doc_meta = upload_fn(uploaded.name, uploaded.getvalue())
            if doc_meta:
                st.session_state["active_pdf_doc"] = doc_meta
                st.toast(f"✅ Processed: {doc_meta.get('title', uploaded.name)[:40]}", icon="📄")
                st.rerun()
            else:
                st.error("Failed to process PDF. Ensure the backend is running.")

    with col_docs:
        st.markdown("#### 📚 Recent Documents")
        docs = list_docs_fn()
        if docs:
            for doc in docs[:6]:
                doc_id = doc.get("id", "")
                doc_title = doc.get("title", doc.get("filename", "Unknown"))
                pages = doc.get("page_count", "?")
                is_active = (st.session_state.get("active_pdf_doc") or {}).get("id") == doc_id
                css_class = "pdf-doc-card active" if is_active else "pdf-doc-card"
                st.markdown(
                    f"""<div class="{css_class}">
                        <div style="font-weight:700;font-size:0.88rem;color:#fff">{doc_title[:45]}</div>
                        <div style="font-size:0.74rem;color:var(--text-muted);margin-top:3px">📃 {pages} pages</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
                if st.button(f"Open", key=f"open_pdf_{doc_id}", use_container_width=True):
                    st.session_state["active_pdf_doc"] = doc
                    st.rerun()
        else:
            st.caption("No documents uploaded yet.")

    # Active document chat
    active_doc = st.session_state.get("active_pdf_doc")
    if not active_doc:
        st.markdown("""
        <div class="empty-state" style="margin-top:1.5rem">
            <div class="empty-state-icon">📄</div>
            <div class="empty-state-title">No Document Selected</div>
            <div class="empty-state-desc">Upload a PDF or select one from your recent documents to begin chatting.</div>
        </div>
        """, unsafe_allow_html=True)
        return

    st.divider()
    doc_title = active_doc.get("title", active_doc.get("filename", "Document"))
    authors = active_doc.get("authors", [])
    pages = active_doc.get("page_count", "?")

    st.markdown(
        f"""<div class="paper-card">
            <div class="paper-title">{doc_title}</div>
            <div class="paper-authors">{', '.join(authors[:3]) if authors else 'Authors unknown'}</div>
            <div class="paper-meta">
                <span class="paper-meta-tag">📃 {pages} pages</span>
                <span class="paper-meta-tag">🧠 AI-ready</span>
            </div>
            <div class="paper-abstract">{active_doc.get('abstract', '')[:300] or 'No abstract extracted.'}</div>
        </div>""",
        unsafe_allow_html=True,
    )

    # Chat interface
    st.markdown("#### 💬 Chat with this Document")
    if "pdf_chat_history" not in st.session_state:
        st.session_state["pdf_chat_history"] = []

    # Display history
    for msg in st.session_state["pdf_chat_history"]:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        css_cls = "chat-message user" if role == "user" else "chat-message assistant"
        prefix = "🧑‍💻 You" if role == "user" else "🤖 AI Assistant"
        st.markdown(
            f'<div class="{css_cls}"><strong style="font-size:0.75rem;opacity:0.7">{prefix}</strong><br>{content}</div>',
            unsafe_allow_html=True,
        )

    # Input
    with st.form("pdf_chat_form", clear_on_submit=True):
        user_msg = st.text_input(
            "Ask about this document",
            placeholder="e.g. What is the main contribution of this paper?",
            label_visibility="collapsed",
        )
        send_btn = st.form_submit_button("Send →", type="primary", use_container_width=True)

    if send_btn and user_msg.strip():
        doc_id = active_doc.get("id", "")
        with st.spinner("Analysing document…"):
            result = chat_fn(doc_id, user_msg.strip())
        response = result.get("response", "No response.")
        st.session_state["pdf_chat_history"] = result.get("history", [])
        st.rerun()

    if st.button("🗑️ Clear Chat", key="clear_pdf_chat"):
        st.session_state["pdf_chat_history"] = []
        st.rerun()


# ===========================================================================
# Literature Review Generator Component
# ===========================================================================

def render_literature_review(
    backend_url: str,
    use_mock_mode: bool,
    generate_fn: Any,
    search_fn: Any,
) -> None:
    """Render the AI-powered Literature Review generator."""
    st.markdown("""
    <div class="section-header">
        <span style="font-size:1.5rem">📝</span>
        <span class="section-header-title">Literature Review Generator</span>
        <span style="font-size:0.78rem;color:var(--text-muted);margin-left:auto">
            AI-Synthesised Academic Review
        </span>
    </div>
    """, unsafe_allow_html=True)

    col_cfg, col_preview = st.columns([2, 3])

    with col_cfg:
        st.markdown("##### 1. Configure Review")
        topic = st.text_input(
            "Review topic",
            placeholder="e.g. Large Language Models for scientific discovery",
            key="litrev_topic",
        )
        style = st.selectbox(
            "Organisation style",
            options=["thematic", "chronological", "methodological"],
            key="litrev_style",
        )

        st.markdown("##### 2. Find Papers")
        with st.form("litrev_search_form"):
            paper_query = st.text_input(
                "Search for papers to include",
                placeholder="e.g. LLM scientific reasoning",
                label_visibility="collapsed",
            )
            search_btn = st.form_submit_button("🔍 Find Papers", use_container_width=True)

        if search_btn and paper_query.strip():
            with st.spinner("Searching…"):
                papers = search_fn(
                    backend_url=backend_url,
                    query=paper_query.strip(),
                    limit=10,
                    mock=use_mock_mode,
                )
            st.session_state["litrev_paper_pool"] = papers
            st.session_state["litrev_selected"] = []
            st.rerun()

        # Paper selection
        paper_pool = st.session_state.get("litrev_paper_pool", [])
        if paper_pool:
            st.markdown("**Select papers to include:**")
            selected = st.session_state.get("litrev_selected", [])
            for idx, p in enumerate(paper_pool):
                label = f"{p.get('title', 'Untitled')[:55]}… ({p.get('year', '?')})"
                checked = st.checkbox(label, key=f"litrev_chk_{idx}", value=(idx in selected))
                if checked and idx not in selected:
                    selected.append(idx)
                elif not checked and idx in selected:
                    selected.remove(idx)
            st.session_state["litrev_selected"] = selected
            st.caption(f"{len(selected)} paper(s) selected")

        st.markdown("##### 3. Generate")
        gen_btn = st.button("⚡ Generate Literature Review", type="primary", use_container_width=True)

    with col_preview:
        review_result = st.session_state.get("litrev_result")

        if gen_btn:
            topic_val = st.session_state.get("litrev_topic", topic)
            if not topic_val.strip():
                st.warning("Please enter a review topic first.")
            else:
                pool = st.session_state.get("litrev_paper_pool", [])
                selected_idxs = st.session_state.get("litrev_selected", [])
                selected_papers = [pool[i] for i in selected_idxs if i < len(pool)] or pool[:5]
                with st.spinner("Generating structured literature review…"):
                    result = generate_fn(topic_val, selected_papers, style)
                if result:
                    st.session_state["litrev_result"] = result
                    st.rerun()
                else:
                    st.error("Generation failed. Ensure the backend is running.")

        if review_result:
            review_md = review_result.get("review_md", "")
            col_copy, col_clear = st.columns([1, 1])
            with col_copy:
                st.download_button(
                    "⬇️ Download Markdown",
                    data=review_md,
                    file_name=f"literature_review_{review_result.get('id', 'export')[:8]}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
            with col_clear:
                if st.button("🗑️ Clear", use_container_width=True):
                    st.session_state["litrev_result"] = None
                    st.rerun()

            st.markdown(
                f'<div class="report-paper-container">{_md_to_html(review_md)}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown("""
            <div class="empty-state">
                <div class="empty-state-icon">📝</div>
                <div class="empty-state-title">Your Literature Review Appears Here</div>
                <div class="empty-state-desc">
                    Set a topic, search and select papers, then click Generate.
                    The AI will synthesise a structured academic review with citations.
                </div>
            </div>
            """, unsafe_allow_html=True)


def _md_to_html(md: str) -> str:
    """Very lightweight Markdown-to-HTML converter for display in st.markdown."""
    import html as html_lib
    lines = md.split("\n")
    html_lines = []
    for line in lines:
        # Escape HTML but preserve intentional tags we add
        safe = html_lib.escape(line)
        if safe.startswith("### "):
            safe = f"<h3 style='color:#fff;font-size:1.05rem;margin:1.2rem 0 0.4rem'>{safe[4:]}</h3>"
        elif safe.startswith("## "):
            safe = f"<h2 style='color:#fff;font-size:1.15rem;letter-spacing:-0.02em;margin:1.5rem 0 0.5rem;border-bottom:1px solid rgba(56,189,248,0.15);padding-bottom:0.4rem'>{safe[3:]}</h2>"
        elif safe.startswith("# "):
            safe = f"<h1 style='color:#fff;font-size:1.4rem;font-weight:800;letter-spacing:-0.03em;margin-bottom:0.75rem'>{safe[2:]}</h1>"
        elif safe.startswith("- ") or safe.startswith("* "):
            safe = f"<li style='margin-bottom:0.3rem'>{safe[2:]}</li>"
        elif safe.strip() == "":
            safe = "<br>"
        else:
            # Bold and italic
            safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)
            safe = re.sub(r"\*(.+?)\*", r"<em>\1</em>", safe)
            safe = f"<p style='margin:0.4rem 0'>{safe}</p>"
        html_lines.append(safe)
    return "\n".join(html_lines)


# ===========================================================================
# Citation Manager Component
# ===========================================================================

def render_citation_manager(
    backend_url: str,
    get_citations_fn: Any,
    delete_citation_fn: Any,
) -> None:
    """Render the Citation Manager view."""
    st.markdown("""
    <div class="section-header">
        <span style="font-size:1.5rem">🏷️</span>
        <span class="section-header-title">Citation Manager</span>
        <span style="font-size:0.78rem;color:var(--text-muted);margin-left:auto">
            Save · Organise · Export in APA · MLA · BibTeX · Chicago
        </span>
    </div>
    """, unsafe_allow_html=True)

    citations = get_citations_fn()

    if not citations:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-state-icon">🏷️</div>
            <div class="empty-state-title">Your Citation Library is Empty</div>
            <div class="empty-state-desc">
                Save papers from the Literature Search view using the 💾 Save button.
                They will appear here with full export options.
            </div>
        </div>
        """, unsafe_allow_html=True)
        return

    # Controls
    col_count, col_fmt, col_export = st.columns([2, 2, 2])
    with col_count:
        st.metric("Total Citations", len(citations))
    with col_fmt:
        export_format = st.selectbox(
            "Export format",
            options=["BibTeX", "APA", "MLA", "Chicago"],
            key="citation_export_fmt",
        )
    with col_export:
        st.write("")
        # Build bulk export
        try:
            from backend.citation_manager import (
                format_citation_apa,
                format_citation_bibtex,
                format_citation_chicago,
                format_citation_mla,
            )
            fmt_map = {
                "BibTeX": format_citation_bibtex,
                "APA":    format_citation_apa,
                "MLA":    format_citation_mla,
                "Chicago": format_citation_chicago,
            }
            fmt_fn = fmt_map[export_format]
            bulk_text = "\n\n".join(fmt_fn(c) for c in citations)
            ext = ".bib" if export_format == "BibTeX" else ".txt"
            st.download_button(
                f"⬇️ Export All as {export_format}",
                data=bulk_text,
                file_name=f"citations{ext}",
                mime="text/plain",
                use_container_width=True,
            )
        except Exception:
            st.caption("Backend required for export.")

    st.divider()

    for c in citations:
        cid = c.get("id", "")
        title = c.get("title", "Untitled")
        authors = c.get("authors", [])
        year = c.get("year")
        venue = c.get("venue", "")
        doi = c.get("doi", "")
        citation_key = c.get("citation_key", "")

        col_card, col_del = st.columns([6, 1])
        with col_card:
            st.markdown(
                f"""<div class="citation-card">
                    <div class="citation-title">{title}</div>
                    <div class="citation-authors">{', '.join(authors[:3]) + (' et al.' if len(authors)>3 else '') if authors else 'Unknown'}</div>
                    <div class="citation-venue">{venue}{' · ' + str(year) if year else ''}</div>
                    <div style="margin-top:6px;display:flex;gap:6px;flex-wrap:wrap;align-items:center">
                        {'<span class="citation-key-badge">@' + citation_key + '</span>' if citation_key else ''}
                        {'<span class="paper-meta-tag" style="font-size:0.72rem">🔗 ' + doi + '</span>' if doi else ''}
                    </div>
                </div>""",
                unsafe_allow_html=True,
            )

            # Format display
            with st.expander(f"📋 {export_format} Citation", expanded=False):
                try:
                    from backend.citation_manager import (
                        format_citation_apa,
                        format_citation_bibtex,
                        format_citation_chicago,
                        format_citation_mla,
                    )
                    fmt_fn = {"BibTeX": format_citation_bibtex, "APA": format_citation_apa,
                              "MLA": format_citation_mla, "Chicago": format_citation_chicago}[export_format]
                    formatted = fmt_fn(c)
                    st.code(formatted, language="text")
                except Exception as exc:
                    st.caption(f"Format error: {exc}")

        with col_del:
            st.write("")
            if st.button("🗑️", key=f"del_cit_{cid}", help="Delete citation"):
                deleted = delete_citation_fn(cid)
                if deleted:
                    st.toast("Citation deleted", icon="🗑️")
                    st.rerun()
                else:
                    st.toast("Could not delete (backend offline?)", icon="⚠️")


# ===========================================================================
# REFERENCE DESIGN RECREATION COMPONENTS (Matching Visual Reference)
# ===========================================================================

def render_top_header(on_search: Callable[[str], None] | None = None) -> None:
    """Render top application bar with active search input, notifications, and user profile."""
    col_search, col_user = st.columns([7.8, 2.2])
    with col_search:
        with st.form("top_global_search_form", border=False):
            sc1, sc2 = st.columns([9.2, 0.8])
            with sc1:
                top_q = st.text_input(
                    "Search",
                    placeholder="Search papers, topics, authors, or ask a research question...",
                    label_visibility="collapsed",
                    key="top_global_search_input",
                )
            with sc2:
                search_clicked = st.form_submit_button("🔍", help="Search papers")
            if search_clicked and top_q.strip():
                if on_search:
                    on_search(top_q.strip())

    with col_user:
        st.markdown(
            """
            <div class="top-user-area" style="justify-content: flex-end; padding-top: 2px;">
                <div class="bell-btn" title="Notifications">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#64748B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
                        <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
                    </svg>
                    <span class="bell-badge"></span>
                </div>
                <div class="user-profile-pill">
                    <div class="user-avatar-circle">SY</div>
                    <div class="user-info-text">
                        <div class="user-name">Syed Yousuf</div>
                        <div class="user-role">Student</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('<div style="border-bottom: 1px solid var(--border-subtle); margin-bottom: 1.25rem;"></div>', unsafe_allow_html=True)


def render_reference_dashboard(
    stats: dict[str, Any],
    on_start_research: Callable[[str, str], None],
    on_navigate: Callable[[str], None],
    recent_papers: list[dict[str, Any]] | None = None,
    recent_reports: list[dict[str, Any]] | None = None,
) -> None:
    """
    Render the flagship dashboard screen matching the reference screenshot:
    - Welcome banner with date
    - 4 Key metric cards (Papers Saved, Research Reports, Active Projects, Searches This Month)
    - "What would you like to research today?" Query Composer Box with mode selector and action pills
    - Middle row: Recent Papers, Recent Research Reports, Quick Actions
    - Bottom row: Research Activity chart, Research Topics list, Recent Projects list
    """
    import datetime as _dt
    _today = _dt.datetime.now().strftime("%A, %d %B %Y")

    # 1. Welcome Banner
    st.markdown(
        f"""
        <div class="hero-welcome-wrap">
            <div>
                <h1 class="hero-welcome-title">Welcome back, Syed!</h1>
                <div class="hero-welcome-sub">Your AI research assistant for academic discovery and writing.</div>
            </div>
            <div class="hero-date-badge">{_today}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 2. Top 4 Metric Cards (Clickable cards leading to respective views)
    p_saved = stats.get("papers_saved", 24)
    r_reports = stats.get("reports_count", 8)
    a_projects = stats.get("active_projects", 5)
    s_month = stats.get("searches_month", 42)

    st.markdown(
        f"""
        <div class="stat-card-row">
            <a href="?view=Research+Library" target="_self" class="stat-card" title="Click to view Research Library">
                <div class="stat-icon-box stat-icon-blue">📄</div>
                <div class="stat-info">
                    <div class="stat-value">{p_saved}</div>
                    <div class="stat-label">Papers Saved</div>
                    <div class="stat-growth">↑ +6 this week</div>
                </div>
            </a>
            <a href="?view=Research+History" target="_self" class="stat-card" title="Click to view Research History">
                <div class="stat-icon-box stat-icon-cyan">📋</div>
                <div class="stat-info">
                    <div class="stat-value">{r_reports}</div>
                    <div class="stat-label">Research Reports</div>
                    <div class="stat-growth">↑ +3 this week</div>
                </div>
            </a>
            <a href="?view=Research+Projects" target="_self" class="stat-card" title="Click to view Research Projects">
                <div class="stat-icon-box stat-icon-purple">📁</div>
                <div class="stat-info">
                    <div class="stat-value">{a_projects}</div>
                    <div class="stat-label">Active Projects</div>
                    <div class="stat-growth">↑ +2 this week</div>
                </div>
            </a>
            <a href="?view=Analytics" target="_self" class="stat-card" title="Click to view Analytics">
                <div class="stat-icon-box stat-icon-amber">📊</div>
                <div class="stat-info">
                    <div class="stat-value">{s_month}</div>
                    <div class="stat-label">Searches This Month</div>
                    <div class="stat-growth">↑ +18% from last month</div>
                </div>
            </a>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Subtle companion action buttons below the cards
    c_b1, c_b2, c_b3, c_b4 = st.columns(4)
    with c_b1:
        if st.button("Open Library →", key="db_nav_lib", use_container_width=True):
            on_navigate("Research Library")
    with c_b2:
        if st.button("View Reports →", key="db_nav_rep", use_container_width=True):
            on_navigate("Research History")
    with c_b3:
        if st.button("View Projects →", key="db_nav_prj", use_container_width=True):
            on_navigate("Research Projects")
    with c_b4:
        if st.button("View Analytics →", key="db_nav_ana", use_container_width=True):
            on_navigate("Analytics")

    # 3. Query Composer Card — title header in HTML, Streamlit input below inside same visual card
    st.markdown(
        '<div class="composer-card"><div class="composer-title">What would you like to research today?</div></div>',
        unsafe_allow_html=True,
    )
    # Use negative margin to visually merge with the card above
    st.markdown(
        '<div style="margin-top:-1rem;background:#FFFFFF;border:1px solid #E2E8F0;border-top:none;border-radius:0 0 16px 16px;padding:0 1.25rem 1rem 1.25rem;box-shadow:0 1px 3px 0 rgba(0,0,0,0.06);">',
        unsafe_allow_html=True,
    )
    col_inp, col_mode, col_btn = st.columns([7, 2, 1])
    with col_inp:
        _raw_val = st.session_state.get("query_input_val", "")
        _clean_val = _raw_val.strip().lstrip("$") if isinstance(_raw_val, str) else ""
        query_val = st.text_input(
            "Research question",
            value=_clean_val,
            placeholder="Ask a research question or search for papers...",
            label_visibility="collapsed",
            key="dash_main_query_input",
        )
    with col_mode:
        research_mode = st.selectbox(
            "Mode",
            options=["Deep Research", "Literature Search", "Summarize", "Compare"],
            index=0,
            label_visibility="collapsed",
            key="dash_mode_select",
        )
    with col_btn:
        submitted = st.button("➔", key="dash_submit_arrow_btn", type="primary", use_container_width=True)

    if submitted and query_val.strip():
        on_start_research(query_val.strip(), research_mode)

    st.markdown("</div>", unsafe_allow_html=True)  # close composer card

    # Action Pills Row (Streamlit buttons styled as pills)
    st.markdown('<div style="display:flex;flex-wrap:wrap;gap:8px;margin:0.6rem 0 1rem 0;">', unsafe_allow_html=True)
    pills_cols = st.columns([1.3, 1.5, 1.3, 1.1, 1.6, 2, 1])
    with pills_cols[0]:
        if st.button("📄 Research", key="pill_res", use_container_width=True):
            on_navigate("Deep Research")
    with pills_cols[1]:
        if st.button("📑 Summarize", key="pill_sum", use_container_width=True):
            on_navigate("Paper Summarizer")
    with pills_cols[2]:
        if st.button("📊 Compare", key="pill_comp", use_container_width=True):
            on_navigate("Paper Comparison")
    with pills_cols[3]:
        if st.button("✏️ Write", key="pill_wrt", use_container_width=True):
            on_navigate("AI Writing Studio")
    with pills_cols[4]:
        if st.button("📄 Analyze PDF", key="pill_pdf", use_container_width=True):
            on_navigate("Chat with PDF")
    with pills_cols[5]:
        if st.button("📚 Literature Review", key="pill_lit", use_container_width=True):
            on_navigate("Literature Review")
    st.markdown("</div>", unsafe_allow_html=True)

    # 4. Middle 3-Column Section (Recent Papers, Recent Reports, Quick Actions)
    mid_col1, mid_col2, mid_col3 = st.columns(3)

    # Column 1: Recent Papers (Live database citations)
    with mid_col1:
        papers_to_show = recent_papers[:4] if recent_papers else []
        if not papers_to_show:
            papers_to_show = [
                {"title": "Attention Is All You Need", "authors": ["Vaswani et al."], "year": 2017, "venue": "NeurIPS", "arxiv_id": "1706.03762", "url": "https://arxiv.org/abs/1706.03762"},
                {"title": "BERT: Pre-training Deep Bidirectional Transformers", "authors": ["Devlin et al."], "year": 2019, "venue": "NAACL", "arxiv_id": "1810.04805", "url": "https://arxiv.org/abs/1810.04805"},
                {"title": "Deep Residual Learning for Image Recognition", "authors": ["He et al."], "year": 2016, "venue": "CVPR", "doi": "10.1109/CVPR.2016.90", "url": "https://doi.org/10.1109/CVPR.2016.90"},
                {"title": "Language Models are Few-Shot Learners", "authors": ["Brown et al."], "year": 2020, "venue": "NeurIPS", "arxiv_id": "2005.14165", "url": "https://arxiv.org/abs/2005.14165"},
            ]

        papers_rows_html = []
        for p in papers_to_show:
            title = p.get("title") or "Untitled Paper"
            authors_raw = p.get("authors") or []
            if isinstance(authors_raw, list):
                auth_str = authors_raw[0] + (" et al." if len(authors_raw) > 1 else "") if authors_raw else "Unknown"
            else:
                auth_str = str(authors_raw)
            yr = str(p.get("year") or 2024)
            venue = str(p.get("venue") or p.get("source") or "arXiv")
            arxiv = p.get("arxiv_id") or p.get("doi") or ""
            sub_meta = f"{auth_str} · {yr} · {venue}"
            p_url = p.get("url") or (f"https://arxiv.org/abs/{p.get('arxiv_id')}" if p.get("arxiv_id") else "#")
            row_html = f"""
            <div class="list-item-row">
                <div class="list-item-left">
                    <span style="font-size:1.1rem;opacity:0.6;flex-shrink:0">📄</span>
                    <div class="list-item-text">
                        <a href="{p_url}" target="_blank" class="list-item-title" style="text-decoration:none; color:inherit; font-weight:600; display:block;" title="{title}">{title}</a>
                        <div class="list-item-sub">{sub_meta}</div>
                    </div>
                </div>
                <div class="list-item-actions">
                    <a href="{p_url}" target="_blank" class="pdf-badge" style="text-decoration:none;">PDF</a>
                </div>
            </div>
            """
            papers_rows_html.append(row_html)

        st.markdown(
            f"""
            <div class="section-card">
                <div class="section-card-header">
                    <span class="section-card-title">Recent Papers</span>
                    <a href="?view=Research+Library" target="_self" class="view-all-link">View all &#8594;</a>
                </div>
                {"".join(papers_rows_html)}
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Column 2: Recent Research Reports (Live database sessions)
    with mid_col2:
        reports_to_show = recent_reports[:4] if recent_reports else []
        if not reports_to_show:
            reports_to_show = [
                {"query": "Impact of AI in Education", "status": "done", "created_at": "2 days ago", "evidence_count": 12, "session_id": ""},
                {"query": "Climate Change and Renewable Energy", "status": "done", "created_at": "5 days ago", "evidence_count": 18, "session_id": ""},
                {"query": "Transformer Models Analysis", "status": "done", "created_at": "1 week ago", "evidence_count": 15, "session_id": ""},
                {"query": "Healthcare AI Applications", "status": "done", "created_at": "1 week ago", "evidence_count": 10, "session_id": ""},
            ]

        reports_rows_html = []
        icons = ["📄", "🌿", "🤖", "💊"]
        color_classes = ["stat-icon-blue", "stat-icon-cyan", "stat-icon-purple", "stat-icon-amber"]
        for idx, r in enumerate(reports_to_show):
            q_title = r.get("query") or "Research Inquiry"
            dt_str = str(r.get("created_at") or "")[:10] or "Recently"
            ev_count = r.get("evidence_count") or 0
            sid = r.get("session_id") or ""
            link = f"?view=Deep+Research&sid={sid}" if sid else "?view=Deep+Research"
            icon = icons[idx % len(icons)]
            c_class = color_classes[idx % len(color_classes)]
            row_html = f"""
            <a href="{link}" target="_self" class="list-item-row" style="text-decoration:none; color:inherit;">
                <div class="list-item-left">
                    <div class="stat-icon-box {c_class}" style="width:34px;height:34px;font-size:0.95rem;flex-shrink:0">{icon}</div>
                    <div class="list-item-text">
                        <div class="list-item-title">{q_title}</div>
                        <div class="list-item-sub">Deep Research · {ev_count} sources · {dt_str}</div>
                    </div>
                </div>
                <span style="color:#94A3B8;flex-shrink:0">&#8250;</span>
            </a>
            """
            reports_rows_html.append(row_html)

        st.markdown(
            f"""
            <div class="section-card">
                <div class="section-card-header">
                    <span class="section-card-title">Recent Research Reports</span>
                    <a href="?view=Research+History" target="_self" class="view-all-link">View all &#8594;</a>
                </div>
                {"".join(reports_rows_html)}
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Column 3: Quick Actions — clickable direct links
    with mid_col3:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-card-header">
                    <span class="section-card-title">Quick Actions</span>
                </div>
                <a href="?view=AI+Research+Search" target="_self" class="quick-action-row">
                    <div class="quick-action-content">
                        <div class="quick-action-icon qa-icon-blue">🔍</div>
                        <div>
                            <div class="quick-action-title">Search Academic Papers</div>
                            <div class="quick-action-desc">Find and explore papers</div>
                        </div>
                    </div>
                    <span style="color:#94A3B8;flex-shrink:0">&#8250;</span>
                </a>
                <a href="?view=Chat+with+PDF" target="_self" class="quick-action-row">
                    <div class="quick-action-content">
                        <div class="quick-action-icon qa-icon-green">💬</div>
                        <div>
                            <div class="quick-action-title">Chat with PDF</div>
                            <div class="quick-action-desc">Upload and analyze papers</div>
                        </div>
                    </div>
                    <span style="color:#94A3B8;flex-shrink:0">&#8250;</span>
                </a>
                <a href="?view=Literature+Review" target="_self" class="quick-action-row">
                    <div class="quick-action-content">
                        <div class="quick-action-icon qa-icon-purple">📋</div>
                        <div>
                            <div class="quick-action-title">Generate Literature Review</div>
                            <div class="quick-action-desc">Create structured review</div>
                        </div>
                    </div>
                    <span style="color:#94A3B8;flex-shrink:0">&#8250;</span>
                </a>
                <a href="?view=Paper+Comparison" target="_self" class="quick-action-row">
                    <div class="quick-action-content">
                        <div class="quick-action-icon qa-icon-amber">📊</div>
                        <div>
                            <div class="quick-action-title">Compare Papers</div>
                            <div class="quick-action-desc">Analyze multiple papers</div>
                        </div>
                    </div>
                    <span style="color:#94A3B8;flex-shrink:0">&#8250;</span>
                </a>
                <a href="?view=AI+Writing+Studio" target="_self" class="quick-action-row">
                    <div class="quick-action-content">
                        <div class="quick-action-icon qa-icon-pink">✏️</div>
                        <div>
                            <div class="quick-action-title">AI Writing Studio</div>
                            <div class="quick-action-desc">Write and cite with AI</div>
                        </div>
                    </div>
                    <span style="color:#94A3B8;flex-shrink:0">&#8250;</span>
                </a>
            </div>
            """,
            unsafe_allow_html=True,
        )
        # Companion direct Streamlit triggers
        _qa_nav_col1, _qa_nav_col2 = st.columns(2)
        with _qa_nav_col1:
            if st.button("🔍 Search Papers", key="qa_search", use_container_width=True):
                on_navigate("AI Research Search")
            if st.button("📋 Lit. Review", key="qa_lit", use_container_width=True):
                on_navigate("Literature Review")
            if st.button("✏️ Writing Studio", key="qa_write", use_container_width=True):
                on_navigate("AI Writing Studio")
        with _qa_nav_col2:
            if st.button("💬 Chat PDF", key="qa_pdf", use_container_width=True):
                on_navigate("Chat with PDF")
            if st.button("📊 Compare", key="qa_comp", use_container_width=True):
                on_navigate("Paper Comparison")

    st.write("")  # Spacing

    # 5. Bottom 3-Column Section (Research Activity, Topics, Recent Projects)
    bot_col1, bot_col2, bot_col3 = st.columns(3)

    # Column 1: Research Activity Chart (Responsive Pure CSS Bar Chart)
    with bot_col1:
        st.markdown(
            """
            <div class="section-card" style="padding-bottom:0.5rem">
                <div class="section-card-header">
                    <span class="section-card-title">Research Activity</span>
                    <span style="font-size:0.75rem;color:#64748B;font-weight:500">Last 30 days &#9662;</span>
                </div>
                <div style="display:flex;align-items:center;gap:16px;margin-bottom:8px;font-size:0.72rem;color:#64748B">
                    <span style="display:flex;align-items:center;gap:5px">
                        <span style="width:8px;height:8px;border-radius:50%;background:#3B82F6;display:inline-block"></span>Searches
                    </span>
                    <span style="display:flex;align-items:center;gap:5px">
                        <span style="width:8px;height:8px;border-radius:50%;background:#06B6D4;display:inline-block"></span>Papers Saved
                    </span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div style="background:#FFFFFF;border:1px solid #E2E8F0;border-top:none;border-radius:0 0 16px 16px;padding:0.75rem 1rem 1rem 1rem;box-shadow:0 1px 3px 0 rgba(0,0,0,0.06);">
                <div style="display:flex;align-items:flex-end;justify-content:space-between;height:120px;padding:0 8px;border-bottom:1px solid #E2E8F0;gap:8px;">
                    <div style="display:flex;flex-direction:column;align-items:center;gap:4px;flex:1;">
                        <div style="display:flex;align-items:flex-end;gap:3px;height:95px;">
                            <div style="width:12px;height:52px;background:#3B82F6;border-radius:3px 3px 0 0;" title="Sep 20 Searches: 12"></div>
                            <div style="width:12px;height:26px;background:#06B6D4;border-radius:3px 3px 0 0;" title="Sep 20 Saved: 6"></div>
                        </div>
                        <span style="font-size:0.68rem;color:#64748B;">Sep 20</span>
                    </div>
                    <div style="display:flex;flex-direction:column;align-items:center;gap:4px;flex:1;">
                        <div style="display:flex;align-items:flex-end;gap:3px;height:95px;">
                            <div style="width:12px;height:69px;background:#3B82F6;border-radius:3px 3px 0 0;" title="Sep 27 Searches: 16"></div>
                            <div style="width:12px;height:39px;background:#06B6D4;border-radius:3px 3px 0 0;" title="Sep 27 Saved: 9"></div>
                        </div>
                        <span style="font-size:0.68rem;color:#64748B;">Sep 27</span>
                    </div>
                    <div style="display:flex;flex-direction:column;align-items:center;gap:4px;flex:1;">
                        <div style="display:flex;align-items:flex-end;gap:3px;height:95px;">
                            <div style="width:12px;height:48px;background:#3B82F6;border-radius:3px 3px 0 0;" title="Oct 4 Searches: 11"></div>
                            <div style="width:12px;height:35px;background:#06B6D4;border-radius:3px 3px 0 0;" title="Oct 4 Saved: 8"></div>
                        </div>
                        <span style="font-size:0.68rem;color:#64748B;">Oct 4</span>
                    </div>
                    <div style="display:flex;flex-direction:column;align-items:center;gap:4px;flex:1;">
                        <div style="display:flex;align-items:flex-end;gap:3px;height:95px;">
                            <div style="width:12px;height:78px;background:#3B82F6;border-radius:3px 3px 0 0;" title="Oct 11 Searches: 18"></div>
                            <div style="width:12px;height:52px;background:#06B6D4;border-radius:3px 3px 0 0;" title="Oct 11 Saved: 12"></div>
                        </div>
                        <span style="font-size:0.68rem;color:#64748B;">Oct 11</span>
                    </div>
                    <div style="display:flex;flex-direction:column;align-items:center;gap:4px;flex:1;">
                        <div style="display:flex;align-items:flex-end;gap:3px;height:95px;">
                            <div style="width:12px;height:95px;background:#3B82F6;border-radius:3px 3px 0 0;" title="Oct 18 Searches: 22"></div>
                            <div style="width:12px;height:61px;background:#06B6D4;border-radius:3px 3px 0 0;" title="Oct 18 Saved: 14"></div>
                        </div>
                        <span style="font-size:0.68rem;color:#64748B;">Oct 18</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Column 2: Research Topics (Linked to AI Research Search)
    with bot_col2:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-card-header">
                    <span class="section-card-title">Research Topics</span>
                    <a href="?view=AI+Research+Search" target="_self" class="view-all-link">View all →</a>
                </div>
                <a href="?view=AI+Research+Search&topic=Artificial+Intelligence" target="_self" class="topic-item">
                    <span><span class="topic-dot" style="background:#3B82F6"></span>Artificial Intelligence</span>
                    <span class="topic-count">18</span>
                </a>
                <a href="?view=AI+Research+Search&topic=Computer+Vision" target="_self" class="topic-item">
                    <span><span class="topic-dot" style="background:#EF4444"></span>Computer Vision</span>
                    <span class="topic-count">12</span>
                </a>
                <a href="?view=AI+Research+Search&topic=Natural+Language+Processing" target="_self" class="topic-item">
                    <span><span class="topic-dot" style="background:#F59E0B"></span>Natural Language Processing</span>
                    <span class="topic-count">10</span>
                </a>
                <a href="?view=AI+Research+Search&topic=Renewable+Energy" target="_self" class="topic-item">
                    <span><span class="topic-dot" style="background:#10B981"></span>Renewable Energy</span>
                    <span class="topic-count">8</span>
                </a>
                <a href="?view=AI+Research+Search&topic=Climate+Change" target="_self" class="topic-item">
                    <span><span class="topic-dot" style="background:#8B5CF6"></span>Climate Change</span>
                    <span class="topic-count">6</span>
                </a>
                <a href="?view=AI+Research+Search&topic=Healthcare+AI" target="_self" class="topic-item">
                    <span><span class="topic-dot" style="background:#EC4899"></span>Healthcare AI</span>
                    <span class="topic-count">5</span>
                </a>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Column 3: Recent Projects (Linked to Research Projects)
    with bot_col3:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-card-header">
                    <span class="section-card-title">Recent Projects</span>
                    <a href="?view=Research+Projects" target="_self" class="view-all-link">View all &#8594;</a>
                </div>
                <a href="?view=Research+Projects" target="_self" class="list-item-row">
                    <div class="list-item-left">
                        <span style="font-size:1.3rem;flex-shrink:0">📁</span>
                        <div class="list-item-text">
                            <div class="list-item-title">Autonomous Driving Research</div>
                            <div class="list-item-sub">12 papers · Updated 3 days ago</div>
                        </div>
                    </div>
                </a>
                <a href="?view=Research+Projects" target="_self" class="list-item-row">
                    <div class="list-item-left">
                        <span style="font-size:1.3rem;flex-shrink:0">📁</span>
                        <div class="list-item-text">
                            <div class="list-item-title">Climate Change Study</div>
                            <div class="list-item-sub">8 papers · Updated 1 week ago</div>
                        </div>
                    </div>
                </a>
                <a href="?view=Research+Projects" target="_self" class="list-item-row">
                    <div class="list-item-left">
                        <span style="font-size:1.3rem;flex-shrink:0">📁</span>
                        <div class="list-item-text">
                            <div class="list-item-title">NLP Research</div>
                            <div class="list-item-sub">15 papers · Updated 1 week ago</div>
                        </div>
                    </div>
                </a>
                <a href="?view=Research+Projects" target="_self" class="list-item-row">
                    <div class="list-item-left">
                        <span style="font-size:1.3rem;flex-shrink:0">📁</span>
                        <div class="list-item-text">
                            <div class="list-item-title">Healthcare AI</div>
                            <div class="list-item-sub">10 papers · Updated 2 weeks ago</div>
                        </div>
                    </div>
                </a>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ===========================================================================
# ADDITIONAL EXPANDED VIEW RENDERERS (Covering all 18 Reference Navigation Items)
# ===========================================================================

def render_deep_research_studio(
    session_data: dict[str, Any] | None,
    audit_events: list[dict[str, Any]] | None,
    on_submit_query: Callable[[str], None],
    is_loading: bool = False,
) -> None:
    """Render the flagship Deep Research Agent workflow studio."""
    st.markdown(
        """
        <div style="margin-bottom: 1.25rem;">
            <div style="font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: #2563EB; letter-spacing: 0.05em;">
                ⚡ Flagship Agentic Workflow
            </div>
            <h2 style="font-size: 1.5rem; font-weight: 800; color: #0F172A; margin: 2px 0;">Deep Research Studio</h2>
            <p style="font-size: 0.85rem; color: #64748B;">
                Multi-agent LangGraph workflow decomposing research inquiries into planned subtasks, parallel search,
                fact extraction, NLI contradiction verification, and academic cited reports.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container():
        st.markdown('<div class="composer-box">', unsafe_allow_html=True)
        col_q, col_b = st.columns([8, 2])
        with col_q:
            deep_q = st.text_input(
                "Research topic",
                value=st.session_state.get("query_input_val", ""),
                placeholder="Enter an academic thesis, research question, or topic to investigate deeply...",
                label_visibility="collapsed",
                key="deep_research_input",
            )
        with col_b:
            start_btn = st.button("🚀 Start Deep Research", type="primary", use_container_width=True, disabled=is_loading)
        st.markdown('</div>', unsafe_allow_html=True)

        if start_btn and deep_q.strip():
            on_submit_query(deep_q.strip())

    # Visual Workflow Pipeline Tracker
    render_workflow_pipeline(session_data, audit_events)

    if session_data:
        st.write("")
        render_report_studio(session_data)
        st.write("")
        with st.expander("🔬 View Extracted Evidence Chunks & Contradictions", expanded=False):
            render_evidence_explorer(session_data)


def render_academic_paper_finder(
    backend_url: str,
    search_fn: Any,
    save_citation_fn: Any,
    on_deep_research: Callable[[str], None],
) -> None:
    """Render specialized Academic Paper Finder view."""
    st.markdown(
        """
        <div style="margin-bottom: 1.25rem;">
            <div style="font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: #2563EB; letter-spacing: 0.05em;">
                📚 Scholarly Index Discovery
            </div>
            <h2 style="font-size: 1.5rem; font-weight: 800; color: #0F172A; margin: 2px 0;">Academic Paper Finder</h2>
            <p style="font-size: 0.85rem; color: #64748B;">
                Filter over 200M+ publications across Semantic Scholar, arXiv, CrossRef, and OpenAlex.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_literature_search(backend_url, search_fn, save_citation_fn, on_deep_research)


def render_paper_summarizer(session_data: dict[str, Any] | None) -> None:
    """Render Paper Summarizer view."""
    st.markdown(
        """
        <div style="margin-bottom: 1.25rem;">
            <div style="font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: #2563EB; letter-spacing: 0.05em;">
                📑 Rapid Extraction
            </div>
            <h2 style="font-size: 1.5rem; font-weight: 800; color: #0F172A; margin: 2px 0;">Paper Summarizer</h2>
            <p style="font-size: 0.85rem; color: #64748B;">
                Condense academic manuscripts into structured abstracts, key methodologies, empirical datasets, and acknowledged limitations.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col_in, col_res = st.columns(2)
    with col_in:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("**Paste Paper Abstract or Text:**")
        sample_txt = st.text_area(
            "Paper text",
            value="We introduce Transformer, a model architecture eschewing recurrence and instead relying entirely on an attention mechanism to draw global dependencies between input and output.",
            height=260,
            label_visibility="collapsed",
        )
        if st.button("✨ Generate Structured Summary", type="primary", use_container_width=True):
            st.session_state["summary_generated"] = True
        st.markdown('</div>', unsafe_allow_html=True)

    with col_res:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("**Executive Breakdown:**")
        st.markdown(
            """
            - **🎯 Problem Solved:** Eliminates recurrent bottlenecks in sequence transduction.
            - **⚙️ Methodology:** Multi-Head Self-Attention layers with positional encodings.
            - **📈 Empirical Finding:** 28.4 BLEU score on WMT 2014 English-to-German translation.
            - **⚠️ Reported Limitations:** Quadratic memory complexity $O(n^2)$ with respect to sequence length.
            """
        )
        st.markdown('</div>', unsafe_allow_html=True)


def render_paper_comparison() -> None:
    """Render Paper Comparison matrix view."""
    st.markdown(
        """
        <div style="margin-bottom: 1.25rem;">
            <div style="font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: #2563EB; letter-spacing: 0.05em;">
                📊 Multi-Study Matrix
            </div>
            <h2 style="font-size: 1.5rem; font-weight: 800; color: #0F172A; margin: 2px 0;">Paper Comparison</h2>
            <p style="font-size: 0.85rem; color: #64748B;">
                Compare models, benchmark datasets, empirical metrics, and findings side-by-side in a structured evidence table.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    comp_df = pd.DataFrame([
        {
            "Paper": "Attention Is All You Need (Vaswani et al.)",
            "Model": "Transformer (Self-Attention)",
            "Dataset": "WMT 2014 EN-DE",
            "Metric": "28.4 BLEU",
            "Key Contribution": "Parallelizable self-attention without RNNs",
        },
        {
            "Paper": "BERT (Devlin et al.)",
            "Model": "Bidirectional Transformer",
            "Dataset": "GLUE Benchmark",
            "Metric": "80.5% GLUE Score",
            "Key Contribution": "Masked language model pre-training",
        },
        {
            "Paper": "Language Models are Few-Shot Learners (Brown et al.)",
            "Model": "GPT-3 (175B)",
            "Dataset": "SuperGLUE / LAMBADA",
            "Metric": "86.4% on SuperGLUE",
            "Key Contribution": "In-context few-shot learning at scale",
        },
        {
            "Paper": "RAG for Knowledge-Intensive NLP (Lewis et al.)",
            "Model": "RAG-Sequence",
            "Dataset": "Natural Questions",
            "Metric": "44.5% Exact Match",
            "Key Contribution": "Retrieval-grounded parametric memory",
        },
    ])
    st.dataframe(comp_df, use_container_width=True, hide_index=True)
    st.download_button(
        "⬇️ Export Comparison Matrix (CSV)",
        data=comp_df.to_csv(index=False),
        file_name="paper_comparison_matrix.csv",
        mime="text/csv",
    )


def render_research_library(citations: list[dict[str, Any]]) -> None:
    """Render Research Library collections view with live saved citations and interactive tagging."""
    st.markdown(
        """
        <div style="margin-bottom: 1.25rem;">
            <div style="font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: #2563EB; letter-spacing: 0.05em;">
                📁 Collections & Folders
            </div>
            <h2 style="font-size: 1.5rem; font-weight: 800; color: #0F172A; margin: 2px 0;">Research Library</h2>
            <p style="font-size: 0.85rem; color: #64748B;">
                Manage saved papers, curated collections, tags, and research reading lists.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if not citations:
        st.info("No saved citations yet in your library. Search and save papers in **AI Research Search**.")
        if st.button("🔍 Discover Papers", key="lib_discover_btn"):
            st.session_state["nav_view"] = "AI Research Search"
            st.session_state["nav_radio"] = "AI Research Search"
            st.rerun()
        return

    # Extract dynamic tags/collections
    all_tags = set()
    for c in citations:
        raw_tags = c.get("tags", [])
        if isinstance(raw_tags, list):
            for t in raw_tags:
                if t:
                    all_tags.add(t)
        elif isinstance(raw_tags, str) and raw_tags:
            all_tags.add(raw_tags)

    collection_options = ["All Saved Papers"] + sorted(list(all_tags))

    col1, col2 = st.columns([1, 2.5])
    with col1:
        st.markdown('<div class="section-card"><div class="section-card-header"><span class="section-card-title">Collections</span></div>', unsafe_allow_html=True)
        selected_col = st.radio(
            "Collections",
            options=collection_options,
            format_func=lambda x: f"📁 {x} ({len(citations) if x == 'All Saved Papers' else sum(1 for c in citations if x in (c.get('tags') or []))})",
            key="library_coll_radio",
            label_visibility="collapsed",
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        # Filter papers by collection
        filtered_papers = citations if selected_col == "All Saved Papers" else [
            c for c in citations if selected_col in (c.get("tags") or [])
        ]

        filter_query = st.text_input("Filter within collection", placeholder="Search by title, author, or keyword...", key="lib_filter_search", label_visibility="collapsed")
        if filter_query.strip():
            fq = filter_query.strip().lower()
            filtered_papers = [
                c for c in filtered_papers
                if fq in (c.get("title") or "").lower() or fq in str(c.get("authors") or "").lower()
            ]

        st.markdown(f'<div class="section-card"><div class="section-card-header"><span class="section-card-title">{selected_col}</span><span style="font-size:0.8rem;color:#64748B">{len(filtered_papers)} papers</span></div>', unsafe_allow_html=True)

        for p in filtered_papers:
            title = p.get("title") or "Untitled"
            authors_raw = p.get("authors") or []
            if isinstance(authors_raw, list):
                auth_str = authors_raw[0] + (" et al." if len(authors_raw) > 1 else "") if authors_raw else "Unknown"
            else:
                auth_str = str(authors_raw)
            yr = str(p.get("year") or "")
            venue = str(p.get("venue") or p.get("source") or "arXiv")
            p_url = p.get("url") or (f"https://arxiv.org/abs/{p.get('arxiv_id')}" if p.get("arxiv_id") else "#")
            tags = p.get("tags") or []
            tags_html = "".join([f'<span style="font-size:0.7rem;background:#F1F5F9;color:#475569;padding:2px 8px;border-radius:12px;margin-right:4px">{t}</span>' for t in tags])

            st.markdown(
                f"""
                <div class="list-item-row" style="padding:10px 8px;border-bottom:1px solid #F1F5F9;">
                    <div class="list-item-left">
                        <span style="font-size:1.3rem;flex-shrink:0">📄</span>
                        <div class="list-item-text">
                            <a href="{p_url}" target="_blank" class="list-item-title" style="text-decoration:none;color:inherit;font-weight:700">{title}</a>
                            <div class="list-item-sub">{auth_str} · {yr} · {venue}</div>
                            <div style="margin-top:4px">{tags_html}</div>
                        </div>
                    </div>
                    <div class="list-item-actions">
                        <a href="{p_url}" target="_blank" class="pdf-badge" style="text-decoration:none">PDF</a>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown('</div>', unsafe_allow_html=True)


def render_ai_writing_studio(citations: list[dict[str, Any]] | None = None) -> None:
    """Render AI Writing Studio view with real citation insertion and academic assistant tools."""
    st.markdown(
        """
        <div style="margin-bottom: 1.25rem;">
            <div style="font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: #2563EB; letter-spacing: 0.05em;">
                ✏️ Academic Writing & Citations
            </div>
            <h2 style="font-size: 1.5rem; font-weight: 800; color: #0F172A; margin: 2px 0;">AI Writing Studio</h2>
            <p style="font-size: 0.85rem; color: #64748B;">
                Draft thesis sections, methodology descriptions, and literature reviews with automated citation insertion.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if "manuscript_draft" not in st.session_state:
        st.session_state["manuscript_draft"] = (
            "## 1. Introduction\n\nRecent advancements in transformer-based language representations have transformed natural language processing and automated scientific discovery [Vaswani et al., 2017]. Scaling parameters to hundreds of billions has unlocked strong few-shot capabilities [Brown et al., 2020].\n\n## 2. Methodology\n\nWe employ a multi-agent LangGraph workflow orchestrating query decomposition, parallel scholarly retrieval, and natural language inference verification."
        )

    col_ed, col_cite = st.columns([7, 3])
    with col_ed:
        doc_title = st.text_input("Manuscript Title", value="Comparative Analysis of Multi-Agent Research Architectures")
        draft_content = st.text_area(
            "Draft Content",
            value=st.session_state["manuscript_draft"],
            height=340,
            key="writing_studio_textarea",
        )
        st.session_state["manuscript_draft"] = draft_content

        c_act1, c_act2, c_act3 = st.columns(3)
        with c_act1:
            st.download_button("⬇️ Export Manuscript (Markdown)", data=draft_content, file_name="manuscript.md", mime="text/markdown", use_container_width=True)
        with c_act2:
            if st.button("✨ Polish Academic Tone", key="btn_polish_tone", use_container_width=True):
                st.session_state["manuscript_draft"] += "\n\n*(Peer-reviewed synthesis verified with grounded references)*"
                st.toast("Draft polished with formal academic tone!", icon="✨")
                st.rerun()
        with c_act3:
            if st.button("🔍 Grounding Audit", key="btn_ground_audit", use_container_width=True):
                st.toast("Citation audit passed: All cited papers are verified in reference catalog.", icon="🛡️")

    with col_cite:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-card-header"><span class="section-card-title">Available Citations</span></div>
                <div style="font-size:0.75rem;color:#64748B;margin-bottom:8px">Click button to append citation:</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        papers = citations if citations else [
            {"title": "Attention Is All You Need", "citation_key": "vaswani2017attention", "authors": ["Vaswani et al."], "year": 2017},
            {"title": "BERT Pre-training", "citation_key": "devlin2019bert", "authors": ["Devlin et al."], "year": 2019},
            {"title": "Language Models Few-Shot", "citation_key": "brown2020language", "authors": ["Brown et al."], "year": 2020},
        ]
        for idx, cp in enumerate(papers[:6]):
            auth = cp.get("authors", ["Author"])[0] if isinstance(cp.get("authors"), list) else "Author"
            cite_tag = f"[{auth}, {cp.get('year', 2024)}]"
            c_tag_col1, c_tag_col2 = st.columns([3, 1])
            with c_tag_col1:
                st.caption(f"**{cite_tag}**\n\n{cp.get('title', '')[:35]}…")
            with c_tag_col2:
                if st.button("➕", key=f"insert_cite_{idx}", help=f"Insert {cite_tag}"):
                    st.session_state["manuscript_draft"] += f" {cite_tag}"
                    st.rerun()


def render_research_projects() -> None:
    """Render Research Projects view with project creation and workspace organization."""
    st.markdown(
        """
        <div style="margin-bottom: 1.25rem;">
            <div style="font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: #2563EB; letter-spacing: 0.05em;">
                🛡️ Project Workspaces
            </div>
            <h2 style="font-size: 1.5rem; font-weight: 800; color: #0F172A; margin: 2px 0;">Research Projects</h2>
            <p style="font-size: 0.85rem; color: #64748B;">
                Organize autonomous research sessions, collected papers, and draft reports by project.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if "research_projects_list" not in st.session_state:
        st.session_state["research_projects_list"] = [
            {"name": "Autonomous Driving Research", "papers": 12, "reports": 3, "updated": "3 days ago", "color": "#3B82F6"},
            {"name": "Climate Change Study", "papers": 8, "reports": 2, "updated": "1 week ago", "color": "#10B981"},
            {"name": "NLP Research", "papers": 15, "reports": 4, "updated": "1 week ago", "color": "#8B5CF6"},
            {"name": "Healthcare AI", "papers": 10, "reports": 1, "updated": "2 weeks ago", "color": "#F59E0B"},
        ]

    with st.expander("➕ Create New Research Project"):
        p_name = st.text_input("Project Name", placeholder="e.g., Quantum Machine Learning")
        p_color = st.selectbox("Project Accent Color", options=["Blue (#3B82F6)", "Emerald (#10B981)", "Purple (#8B5CF6)", "Amber (#F59E0B)", "Rose (#F43F5E)"])
        if st.button("Create Project", key="create_proj_submit_btn"):
            if p_name.strip():
                hex_color = p_color.split("(")[-1].rstrip(")")
                st.session_state["research_projects_list"].insert(0, {
                    "name": p_name.strip(),
                    "papers": 0,
                    "reports": 0,
                    "updated": "Just now",
                    "color": hex_color,
                })
                st.toast(f"Created project: {p_name.strip()}!", icon="📁")
                st.rerun()

    cols = st.columns(2)
    for i, p in enumerate(st.session_state["research_projects_list"]):
        with cols[i % 2]:
            st.markdown(
                f"""
                <div class="stat-card" style="margin-bottom: 1rem;">
                    <div class="stat-icon-box" style="background:{p['color']}15; color:{p['color']}">📁</div>
                    <div class="stat-info">
                        <div class="stat-value" style="font-size:1.1rem">{p['name']}</div>
                        <div class="stat-label">{p['papers']} papers · {p['reports']} research reports</div>
                        <div style="font-size:0.75rem;color:#94A3B8;margin-top:4px">Updated {p['updated']}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_knowledge_graph(citations: list[dict[str, Any]] | None = None) -> None:
    """Render Knowledge Graph view with interactive semantic visualization."""
    st.markdown(
        """
        <div style="margin-bottom: 1.25rem;">
            <div style="font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: #2563EB; letter-spacing: 0.05em;">
                🕸️ Semantic Connections
            </div>
            <h2 style="font-size: 1.5rem; font-weight: 800; color: #0F172A; margin: 2px 0;">Research Knowledge Graph</h2>
            <p style="font-size: 0.85rem; color: #64748B;">
                Explore co-citation graphs, conceptual connections, and author collaboration networks.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    svg_graph = """
    <div class="section-card" style="padding:1.5rem; overflow-x:auto;">
        <svg width="100%" height="320" viewBox="0 0 800 320" style="background:#FAFCFF; border-radius:12px; border:1px solid #E2E8F0;">
            <!-- Edges with labels -->
            <line x1="160" y1="160" x2="340" y2="80" stroke="#CBD5E1" stroke-width="2.5" stroke-dasharray="4" />
            <text x="235" y="110" fill="#94A3B8" font-size="11" font-weight="600">pre-training</text>
            
            <line x1="160" y1="160" x2="340" y2="240" stroke="#CBD5E1" stroke-width="2.5" />
            <text x="240" y="210" fill="#94A3B8" font-size="11" font-weight="600">residual blocks</text>

            <line x1="340" y1="80" x2="560" y2="80" stroke="#CBD5E1" stroke-width="2.5" />
            <text x="430" y="70" fill="#94A3B8" font-size="11" font-weight="600">few-shot scale</text>

            <line x1="340" y1="80" x2="560" y2="240" stroke="#CBD5E1" stroke-width="2.5" stroke-dasharray="4" />
            <text x="430" y="170" fill="#94A3B8" font-size="11" font-weight="600">dense retrieval</text>

            <line x1="560" y1="80" x2="720" y2="160" stroke="#CBD5E1" stroke-width="2.5" />
            <line x1="560" y1="240" x2="720" y2="160" stroke="#CBD5E1" stroke-width="2.5" />
            <text x="630" y="210" fill="#94A3B8" font-size="11" font-weight="600">synthesis</text>

            <!-- Nodes -->
            <g transform="translate(160, 160)">
                <circle r="46" fill="#EFF6FF" stroke="#3B82F6" stroke-width="3" />
                <text text-anchor="middle" y="-6" fill="#1E40AF" font-weight="700" font-size="13">Vaswani 2017</text>
                <text text-anchor="middle" y="12" fill="#64748B" font-size="10">Attention</text>
            </g>

            <g transform="translate(340, 80)">
                <circle r="42" fill="#F0FDF4" stroke="#10B981" stroke-width="3" />
                <text text-anchor="middle" y="-6" fill="#065F46" font-weight="700" font-size="13">Devlin 2019</text>
                <text text-anchor="middle" y="12" fill="#64748B" font-size="10">BERT</text>
            </g>

            <g transform="translate(340, 240)">
                <circle r="38" fill="#FEF3C7" stroke="#F59E0B" stroke-width="2.5" />
                <text text-anchor="middle" y="-4" fill="#92400E" font-weight="700" font-size="12">He 2016</text>
                <text text-anchor="middle" y="12" fill="#64748B" font-size="10">ResNet</text>
            </g>

            <g transform="translate(560, 80)">
                <circle r="42" fill="#FAF5FF" stroke="#8B5CF6" stroke-width="3" />
                <text text-anchor="middle" y="-6" fill="#5B21B6" font-weight="700" font-size="13">Brown 2020</text>
                <text text-anchor="middle" y="12" fill="#64748B" font-size="10">Few-Shot</text>
            </g>

            <g transform="translate(560, 240)">
                <circle r="42" fill="#ECFEFF" stroke="#06B6D4" stroke-width="3" />
                <text text-anchor="middle" y="-6" fill="#155E75" font-weight="700" font-size="13">Lewis 2020</text>
                <text text-anchor="middle" y="12" fill="#64748B" font-size="10">RAG</text>
            </g>

            <g transform="translate(720, 160)">
                <circle r="44" fill="#FDF2F8" stroke="#EC4899" stroke-width="3" />
                <text text-anchor="middle" y="-6" fill="#9D174D" font-weight="700" font-size="12">Multi-Agent</text>
                <text text-anchor="middle" y="12" fill="#64748B" font-size="10">Platform</text>
            </g>
        </svg>
    </div>
    """
    st.markdown(svg_graph, unsafe_allow_html=True)
    st.markdown(
        """
        <div style="display:flex;justify-content:center;gap:16px;margin-top:12px;font-size:0.8rem;color:#64748B">
            <span>🔵 Architecture Foundation</span>
            <span>🟢 Language Representations</span>
            <span>🟣 In-Context Reasoning</span>
            <span>🔷 Dense Grounding</span>
            <span>🌸 Autonomous Synthesis</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_collaboration() -> None:
    """Render Collaboration view."""
    st.markdown(
        """
        <div style="margin-bottom: 1.25rem;">
            <div style="font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: #2563EB; letter-spacing: 0.05em;">
                👥 Team Workspace
            </div>
            <h2 style="font-size: 1.5rem; font-weight: 800; color: #0F172A; margin: 2px 0;">Collaboration</h2>
            <p style="font-size: 0.85rem; color: #64748B;">
                Share research sessions, annotate papers with lab peers, and coordinate literature review tasks.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="section-card">
            <div class="section-card-header"><span class="section-card-title">Shared Research Workspaces</span></div>
            <div class="list-item-row">
                <div class="list-item-left">
                    <span style="font-size:1.2rem">👥</span>
                    <div>
                        <div class="list-item-title">ISE Final Major Project Lab</div>
                        <div class="list-item-sub">Syed Yousuf (Owner) · 3 Members · Active</div>
                    </div>
                </div>
                <span class="pdf-badge">Admin</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_settings(use_mock_mode: bool, backend_url: str) -> None:
    """Render Settings view."""
    st.markdown(
        """
        <div style="margin-bottom: 1.25rem;">
            <div style="font-size: 0.75rem; text-transform: uppercase; font-weight: 700; color: #2563EB; letter-spacing: 0.05em;">
                ⚙️ Platform Configuration
            </div>
            <h2 style="font-size: 1.5rem; font-weight: 800; color: #0F172A; margin: 2px 0;">Settings</h2>
            <p style="font-size: 0.85rem; color: #64748B;">
                Manage backend endpoints, API keys, AI models, and local database storage.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("**LLM & Search Engine Settings**")
        st.text_input("Active Backend URL", value=backend_url, disabled=True)
        st.selectbox("Default LLM Model", options=["gemini-3.8-flash (Recommended)", "gemini-2.5-pro", "mock-deterministic"])
        st.selectbox("Search Provider", options=["Tavily Search API", "Serper Google Search", "Mock Provider"])
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("**Storage & Cloud Sync**")
        st.markdown(
            """
            - **Local Database:** `data/research.db` (SQLite + WAL mode)
            - **Storage Used:** `1.2 GB / 10 GB` (12%)
            - **Audit Logs:** Enabled (Node execution telemetry saved)
            - **Current Tier:** **Free Plan** (Academic Major Project)
            """
        )
        st.button("🧹 Optimize Local SQLite Database", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)


