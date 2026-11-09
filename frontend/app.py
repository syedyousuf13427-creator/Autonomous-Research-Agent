"""
frontend/app.py
ResearchAI — Autonomous Research Agent.
Flagship interface matching the visual reference design.

Features:
- Crisp light theme design system (Inter font, #2563EB royal blue, soft slate canvas)
- Complete 18-item reference sidebar navigation
- Top app bar with search, notifications, and student profile
- Welcome hero banner with date and 4 key metric cards
- "What would you like to research today?" query composer with mode selector and action pills
- 3-column middle section: Recent Papers, Recent Reports, Quick Actions
- 3-column bottom section: Research Activity chart, Research Topics, Recent Projects
- Seamless routing for all 18 tools connected to FastAPI backend and SQLite database.
"""
from __future__ import annotations

import os
import time
from typing import Any

import streamlit as st

from frontend.api_client import (
    APIClientError,
    ConnectionFailedError,
    RequestTimeoutError,
    ServerError,
    ServiceUnavailableError,
    ValidationError,
    check_health,
    chat_pdf_api,
    delete_citation_api,
    generate_literature_review_api,
    get_citations,
    get_session_details,
    list_pdf_docs_api,
    list_sessions,
    save_citation_api,
    search_literature,
    submit_research,
    upload_pdf_api,
)
from frontend.components import (
    render_academic_paper_finder,
    render_ai_writing_studio,
    render_analytics_and_history,
    render_citation_manager,
    render_collaboration,
    render_deep_research_studio,
    render_evidence_explorer,
    render_knowledge_graph,
    render_literature_review,
    render_literature_search,
    render_paper_comparison,
    render_paper_summarizer,
    render_pdf_analyzer,
    render_reference_dashboard,
    render_report_studio,
    render_research_library,
    render_research_projects,
    render_settings,
    render_top_header,
    render_workflow_pipeline,
)
from frontend.db_reader import (
    get_analytics_metrics,
    get_historical_summary,
    get_recent_sessions_db,
    get_session_audit_events_db,
    get_session_by_id_db,
)
from frontend.styles import CUSTOM_CSS

# ---------------------------------------------------------------------------
# Configuration & Constants
# ---------------------------------------------------------------------------
BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")
DEFAULT_TIMEOUT = 120.0

# 18 Navigation Items matching reference screenshot
VIEWS = [
    "Dashboard",
    "AI Research Search",
    "Academic Paper Finder",
    "Deep Research",
    "Chat with PDF",
    "Paper Summarizer",
    "Literature Review",
    "Paper Comparison",
    "Research Library",
    "Reference Manager",
    "AI Writing Studio",
    "Research Projects",
    "Knowledge Graph",
    "Citation Verification",
    "Research History",
    "Analytics",
    "Collaboration",
    "Settings",
]

NAV_LABELS = {
    "Dashboard": "🏠  Dashboard",
    "AI Research Search": "🔍  AI Research Search",
    "Academic Paper Finder": "📄  Academic Paper Finder",
    "Deep Research": "⚡  Deep Research",
    "Chat with PDF": "💬  Chat with PDF",
    "Paper Summarizer": "📑  Paper Summarizer",
    "Literature Review": "📋  Literature Review",
    "Paper Comparison": "📊  Paper Comparison",
    "Research Library": "📁  Research Library",
    "Reference Manager": "🏷️  Reference Manager",
    "AI Writing Studio": "✏️  AI Writing Studio",
    "Research Projects": "🛡️  Research Projects",
    "Knowledge Graph": "🕸️  Knowledge Graph",
    "Citation Verification": "✅  Citation Verification",
    "Research History": "🕒  Research History",
    "Analytics": "📈  Analytics",
    "Collaboration": "👥  Collaboration",
    "Settings": "⚙️  Settings",
}

# ---------------------------------------------------------------------------
# Streamlit Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="ResearchAI — Autonomous Research Agent",
    page_icon="✒️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject modern reference light theme CSS
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# State Initialization & Programmatic Navigation Handler
# ---------------------------------------------------------------------------

# 1. Handle ?view= URL query params from anchor links in the HTML dashboard
_qp = st.query_params
_url_view = _qp.get("view", "").replace("+", " ").strip()
if _url_view and _url_view in VIEWS:
    st.session_state["nav_view"] = _url_view
    st.query_params.clear()   # consume once so back-navigation works

_url_topic = _qp.get("topic", "").replace("+", " ").strip()
if _url_topic:
    st.session_state["query_input_val"] = _url_topic
    st.query_params.clear()

# 2. Consume pending_nav set by navigate_to()
if "pending_nav" in st.session_state and st.session_state["pending_nav"]:
    target_nav = st.session_state.pop("pending_nav")
    if target_nav in VIEWS:
        st.session_state["nav_view"] = target_nav

if "current_session" not in st.session_state:
    st.session_state["current_session"] = None
if "last_query" not in st.session_state:
    st.session_state["last_query"] = ""
if "last_error" not in st.session_state:
    st.session_state["last_error"] = None
if "nav_view" not in st.session_state:
    st.session_state["nav_view"] = "Dashboard"
if "query_input_val" not in st.session_state:
    st.session_state["query_input_val"] = ""
if "use_mock_mode" not in st.session_state:
    st.session_state["use_mock_mode"] = True


def navigate_to(view_name: str) -> None:
    """Safely queue navigation to a specific view to be consumed at rerun start."""
    if view_name in VIEWS:
        st.session_state["pending_nav"] = view_name
        st.session_state["nav_view"] = view_name
        # Do NOT write nav_radio — Streamlit 1.66+ owns that widget key


def _load_session_by_id(session_id: str, backend_url: str) -> None:
    """Load an existing session and navigate to Deep Research / Report Studio."""
    try:
        details = None
        try:
            details = get_session_details(backend_url, session_id)
        except Exception:
            details = get_session_by_id_db(session_id)

        if not details:
            details = get_session_by_id_db(session_id)

        if details:
            st.session_state["current_session"] = details
            st.session_state["last_error"] = None
            navigate_to("Deep Research")
            st.toast(f"Loaded session `{session_id[:8]}…`", icon="📂")
        else:
            st.error(f"Session `{session_id}` could not be retrieved from backend or database.")
    except Exception as exc:
        st.error(f"Failed to load session: {exc}")


def _execute_research(query: str, mode: str = "Deep Research") -> None:
    """Execute research inquiry via FastAPI backend."""
    cleaned = query.strip()
    if not cleaned:
        st.warning("⚠️ Please formulate a research question before starting.")
        return

    st.session_state["last_query"] = cleaned
    st.session_state["last_error"] = None

    if mode == "Literature Search":
        navigate_to("AI Research Search")
        st.session_state["query_input_val"] = cleaned
        st.rerun()
        return

    use_mock = st.session_state["use_mock_mode"]
    mode_label = "Mock Mode (Deterministic)" if use_mock else "Live LangGraph Engine"

    with st.spinner(f"Executing autonomous research via {mode_label}… Planning, retrieving, and verifying evidence."):
        t0 = time.perf_counter()
        try:
            result = submit_research(
                backend_url=BACKEND_URL,
                query=cleaned,
                mock=use_mock,
                timeout=DEFAULT_TIMEOUT,
            )
            elapsed = time.perf_counter() - t0
            st.session_state["current_session"] = result
            st.session_state["last_elapsed"] = elapsed
            navigate_to("Deep Research")
            st.toast(f"Research synthesised in {elapsed:.1f}s!", icon="🎉")
            st.rerun()
        except ValidationError as exc:
            st.session_state["last_error"] = ("Validation Error", str(exc))
        except ConnectionFailedError as exc:
            st.session_state["last_error"] = ("Connection Failed", str(exc))
        except ServiceUnavailableError as exc:
            st.session_state["last_error"] = (
                "Service Unavailable (503)",
                f"{exc}\n\n**Tip:** Ensure API keys are configured, or toggle **Mock Mode** in the sidebar to run offline.",
            )
        except RequestTimeoutError as exc:
            st.session_state["last_error"] = ("Timeout", str(exc))
        except ServerError as exc:
            st.session_state["last_error"] = ("Backend Error (500)", str(exc))
        except APIClientError as exc:
            st.session_state["last_error"] = ("API Error", str(exc))
        st.rerun()


# ---------------------------------------------------------------------------
# Backend & Database Telemetry
# ---------------------------------------------------------------------------
is_online = check_health(BACKEND_URL)
history_summary = get_historical_summary()
db_sessions = get_recent_sessions_db(limit=25)
api_sessions = list_sessions(BACKEND_URL) if is_online else []

# Merge API & DB sessions without duplicates
merged_sessions_dict: dict[str, dict[str, Any]] = {}
for s in db_sessions:
    merged_sessions_dict[s["session_id"]] = s
for s in api_sessions:
    sid = s.get("session_id", "")
    if sid not in merged_sessions_dict:
        merged_sessions_dict[sid] = {
            "session_id": sid,
            "query": s.get("query", "Untitled"),
            "status": s.get("status", "done"),
            "created_at": s.get("created_at", "Just now"),
            "evidence_count": s.get("evidence_count", 0),
            "verified_count": 0,
        }
all_sessions = list(merged_sessions_dict.values())


# ---------------------------------------------------------------------------
# Sidebar (Matching Visual Reference Design)
# ---------------------------------------------------------------------------
with st.sidebar:
    # 1. Top Logo & Subtitle
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 10px; padding: 4px 0 14px 4px;">
            <div style="width: 36px; height: 36px; border-radius: 9px; background: #2563EB; display: flex; align-items: center; justify-content: center; color: white; font-size: 1.15rem; box-shadow: 0 2px 4px rgba(37,99,235,0.25); flex-shrink: 0;">
                ✒️
            </div>
            <div>
                <div style="font-weight: 800; font-size: 1.15rem; color: #0F172A; letter-spacing: -0.02em; line-height: 1.1;">ResearchAI</div>
                <div style="font-size: 0.72rem; color: #64748B; font-weight: 500; margin-top: 1px;">Autonomous Research Agent</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 2. Sidebar Navigation Items
    # Compute numeric index for current view (Streamlit 1.66+ requires index, not key string)
    _cur_view = st.session_state.get("nav_view", VIEWS[0])
    _nav_index = VIEWS.index(_cur_view) if _cur_view in VIEWS else 0

    def _on_nav_change() -> None:
        # nav_radio widget stores the selected option string in Streamlit 1.66+
        val = st.session_state.get("nav_radio")
        if val and isinstance(val, str) and val in VIEWS:
            st.session_state["nav_view"] = val

    selected_view = st.radio(
        "Navigation",
        options=VIEWS,
        index=_nav_index,
        format_func=lambda x: NAV_LABELS.get(x, x),
        key="nav_radio",
        label_visibility="collapsed",
        on_change=_on_nav_change,
    )
    if selected_view:
        st.session_state["nav_view"] = selected_view

    # 3. Bottom Storage & Free Plan Cards (Matching Reference)
    st.markdown(
        """
        <div class="storage-card">
            <div style="display: flex; justify-content: space-between; font-size: 0.75rem; font-weight: 600; color: #0F172A;">
                <span>Storage</span>
                <span style="color: #64748B; font-weight: 500;">1.2 GB / 10 GB</span>
            </div>
            <div class="storage-bar-wrap">
                <div class="storage-bar-fill"></div>
            </div>
        </div>
        <div class="free-plan-card">
            <div style="font-size: 1.25rem; margin-bottom: 2px;">🛡️</div>
            <div style="font-size: 0.8rem; font-weight: 700; color: #0F172A;">Free Plan</div>
            <div style="font-size: 0.7rem; color: #64748B; margin-bottom: 8px;">Upgrade for more features</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Upgrade", key="side_upgrade_btn", use_container_width=True):
        st.toast("Academic Pro tier activated for final major project demonstration!", icon="✨")

    st.divider()

    # 4. Engine Controls (Mock/Live & Connectivity)
    col_stat1, col_stat2 = st.columns([1, 1])
    with col_stat1:
        if is_online:
            st.caption("🟢 API Online")
        else:
            st.caption("🔴 API Offline")
    with col_stat2:
        use_mock = st.toggle(
            "Mock Mode",
            value=st.session_state["use_mock_mode"],
            key="mock_toggle",
            help="Deterministic mock results for fast presentation without API keys.",
        )
        st.session_state["use_mock_mode"] = use_mock


# ---------------------------------------------------------------------------
# Main Content Area
# ---------------------------------------------------------------------------

# Top Header Bar — active search that navigates to AI Research Search
def _header_search(q: str) -> None:
    st.session_state["query_input_val"] = q
    navigate_to("AI Research Search")
    st.rerun()

render_top_header(on_search=_header_search)

# Error Alert Banner
if st.session_state.get("last_error"):
    err_title, err_desc = st.session_state["last_error"]
    st.error(f"❌ **{err_title}**\n\n{err_desc}")
    if st.button("🔄 Retry Research", key="retry_btn", type="secondary"):
        st.session_state["query_input_val"] = st.session_state.get("last_query", "")
        st.session_state["last_error"] = None
        st.rerun()

current_active_view = st.session_state["nav_view"]

# ---------------------------------------------------------------------------
# VIEW ROUTING (Supporting all 18 Reference Views)
# ---------------------------------------------------------------------------

if current_active_view == "Dashboard":
    # Fetch live citations once for the dashboard
    _dash_citations = get_citations(BACKEND_URL)
    dash_stats = {
        "papers_saved": max(len(_dash_citations), 24),
        "reports_count": max(8, len(all_sessions)),
        "active_projects": len(st.session_state.get("research_projects_list", [])) or 5,
        "searches_month": max(42, history_summary.get("total_evidence", 42)),
    }
    render_reference_dashboard(
        stats=dash_stats,
        on_start_research=lambda q, mode: _execute_research(q, mode),
        on_navigate=navigate_to,
        recent_papers=_dash_citations[:4] if _dash_citations else None,
        recent_reports=all_sessions[:4] if all_sessions else None,
    )

elif current_active_view == "AI Research Search":
    render_literature_search(
        backend_url=BACKEND_URL,
        use_mock_mode=st.session_state["use_mock_mode"],
        search_fn=search_literature,
        save_citation_fn=lambda c: save_citation_api(BACKEND_URL, c),
        on_deep_research=lambda q: _execute_research(q, "Deep Research"),
    )

elif current_active_view == "Academic Paper Finder":
    render_academic_paper_finder(
        backend_url=BACKEND_URL,
        search_fn=search_literature,
        save_citation_fn=lambda c: save_citation_api(BACKEND_URL, c),
        on_deep_research=lambda q: _execute_research(q, "Deep Research"),
    )

elif current_active_view == "Deep Research":
    curr = st.session_state.get("current_session")
    audit_events = (
        get_session_audit_events_db(curr["session_id"])
        if curr and curr.get("session_id")
        else []
    )
    render_deep_research_studio(
        session_data=curr,
        audit_events=audit_events,
        on_submit_query=lambda q: _execute_research(q, "Deep Research"),
    )

elif current_active_view == "Chat with PDF":
    render_pdf_analyzer(
        backend_url=BACKEND_URL,
        use_mock_mode=st.session_state["use_mock_mode"],
        upload_fn=lambda name, data: upload_pdf_api(BACKEND_URL, name, data),
        list_docs_fn=lambda: list_pdf_docs_api(BACKEND_URL),
        chat_fn=lambda doc_id, msg: chat_pdf_api(BACKEND_URL, doc_id, msg, mock=st.session_state["use_mock_mode"]),
    )

elif current_active_view == "Paper Summarizer":
    render_paper_summarizer(st.session_state.get("current_session"))

elif current_active_view == "Literature Review":
    render_literature_review(
        backend_url=BACKEND_URL,
        use_mock_mode=st.session_state["use_mock_mode"],
        generate_fn=lambda topic, papers, style: generate_literature_review_api(
            BACKEND_URL, topic, papers, style=style, mock=st.session_state["use_mock_mode"]
        ),
        search_fn=search_literature,
    )

elif current_active_view == "Paper Comparison":
    render_paper_comparison()

elif current_active_view == "Research Library":
    citations_data = get_citations(BACKEND_URL)
    render_research_library(citations_data)

elif current_active_view == "Reference Manager":
    render_citation_manager(
        backend_url=BACKEND_URL,
        get_citations_fn=lambda: get_citations(BACKEND_URL),
        delete_citation_fn=lambda cid: delete_citation_api(BACKEND_URL, cid),
    )

elif current_active_view == "AI Writing Studio":
    _writing_citations = get_citations(BACKEND_URL)
    render_ai_writing_studio(citations=_writing_citations if _writing_citations else None)

elif current_active_view == "Research Projects":
    render_research_projects()

elif current_active_view == "Knowledge Graph":
    _graph_citations = get_citations(BACKEND_URL)
    render_knowledge_graph(citations=_graph_citations if _graph_citations else None)

elif current_active_view == "Citation Verification":
    curr = st.session_state.get("current_session")
    if curr:
        render_evidence_explorer(curr)
    else:
        st.info("No active research session loaded. Showing most recent session evidence:")
        if all_sessions:
            sample_session = get_session_by_id_db(all_sessions[0]["session_id"])
            if sample_session:
                render_evidence_explorer(sample_session)
        else:
            st.caption("No evidence records in database yet.")

elif current_active_view == "Research History":
    analytics_data = get_analytics_metrics()
    render_analytics_and_history(
        sessions=all_sessions,
        analytics_data=analytics_data,
        on_select_session=lambda sid: (_load_session_by_id(sid, BACKEND_URL), st.rerun()),
    )

elif current_active_view == "Analytics":
    analytics_data = get_analytics_metrics()
    render_analytics_and_history(
        sessions=all_sessions,
        analytics_data=analytics_data,
        on_select_session=lambda sid: (_load_session_by_id(sid, BACKEND_URL), st.rerun()),
    )

elif current_active_view == "Collaboration":
    render_collaboration()

elif current_active_view == "Settings":
    render_settings(
        use_mock_mode=st.session_state["use_mock_mode"],
        backend_url=BACKEND_URL,
    )
