"""
frontend/styles.py
ResearchAI — Autonomous Research Agent.
Modern academic research platform CSS design system matching reference design:
Clean light theme, Inter font, #2563EB brand blue, crisp card borders,
sidebar navigation pills, and responsive layout.
"""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

/* ==========================================================================
   CSS Variables & Design Tokens (Reference Light Theme)
   ========================================================================== */
:root {
    /* Backgrounds */
    --bg-canvas:    #F8FAFC;
    --bg-card:      #FFFFFF;
    --bg-muted:     #F1F5F9;
    --bg-subtle:    #F8FAFC;
    --bg-hover:     #F1F5F9;

    /* Brand Primary (Royal Blue) */
    --primary:       #2563EB;
    --primary-hover: #1D4ED8;
    --primary-light: #EFF6FF;
    --primary-border: #BFDBFE;

    /* Accent Palette (Matching Reference) */
    --accent-blue:   #3B82F6;
    --accent-cyan:   #06B6D4;
    --accent-purple: #8B5CF6;
    --accent-amber:  #F59E0B;
    --accent-emerald:#10B981;
    --accent-rose:   #F43F5E;

    /* Borders */
    --border-subtle: #E2E8F0;
    --border-card:   #E2E8F0;
    --border-hover:  #CBD5E1;

    /* Text */
    --text-primary:   #0F172A;
    --text-secondary: #475569;
    --text-muted:     #64748B;
    --text-faint:     #94A3B8;

    /* Radii */
    --radius-sm:  8px;
    --radius-md:  12px;
    --radius-lg:  16px;
    --radius-xl:  20px;

    /* Shadows */
    --shadow-xs: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
    --shadow-sm: 0 1px 3px 0 rgba(0, 0, 0, 0.06), 0 1px 2px -1px rgba(0, 0, 0, 0.04);
    --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.07), 0 2px 4px -2px rgba(0, 0, 0, 0.05);
}

/* ==========================================================================
   Streamlit Global Overrides (Light Theme Foundation)
   ========================================================================== */
html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    background-color: var(--bg-canvas) !important;
    color: var(--text-primary) !important;
    font-size: 14px;
}

[data-testid="stHeader"] {
    background-color: var(--bg-canvas) !important;
    border-bottom: 1px solid var(--border-subtle) !important;
}

[data-testid="stToolbar"] {
    right: 1.5rem !important;
    top: 0.5rem !important;
}

.main .block-container {
    max-width: 1400px !important;
    padding-top: 1rem !important;
    padding-bottom: 3rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
}

/* Hide default streamlit decoration */
[data-testid="stDecoration"] {
    display: none !important;
}

/* ==========================================================================
   Sidebar Styling (Matching Reference Sidebar)
   ========================================================================== */
[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid var(--border-subtle) !important;
    box-shadow: 1px 0 3px 0 rgba(0, 0, 0, 0.02) !important;
}

[data-testid="stSidebar"] > div:first-child {
    background-color: #FFFFFF !important;
    padding-top: 1rem !important;
    padding-left: 0.75rem !important;
    padding-right: 0.75rem !important;
}

/* Sidebar Radio Navigation -> Pill Buttons */
[data-testid="stSidebar"] div[data-testid="stRadio"] {
    background: transparent !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] > div {
    gap: 3px !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] label {
    display: flex !important;
    align-items: center !important;
    padding: 8px 12px !important;
    border-radius: 10px !important;
    cursor: pointer !important;
    transition: all 0.15s ease-in-out !important;
    margin-bottom: 2px !important;
    border: 1px solid transparent !important;
    background: transparent !important;
    width: 100% !important;
    box-sizing: border-box !important;
}

/* FIX: Explicit high-specificity rules for inner text elements (p, span, div > p) */
[data-testid="stSidebar"] div[data-testid="stRadio"] label p,
[data-testid="stSidebar"] div[data-testid="stRadio"] label span,
[data-testid="stSidebar"] div[data-testid="stRadio"] label div p {
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    color: #475569 !important;
    line-height: 1.4 !important;
    margin: 0 !important;
    padding: 0 !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] label:hover {
    background-color: var(--bg-muted) !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] label:hover p,
[data-testid="stSidebar"] div[data-testid="stRadio"] label:hover span,
[data-testid="stSidebar"] div[data-testid="stRadio"] label:hover div p {
    color: #0F172A !important;
    font-weight: 500 !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked) {
    background-color: var(--primary-light) !important;
    border-color: var(--primary-border) !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked) p,
[data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked) span,
[data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked) div p {
    color: #2563EB !important;
    font-weight: 600 !important;
}

/* Hide native radio circles */
[data-testid="stSidebar"] div[data-testid="stRadio"] label > div:first-child {
    display: none !important;
}

/* Sidebar divider */
[data-testid="stSidebar"] hr {
    margin: 12px 0 !important;
    border-color: var(--border-subtle) !important;
}

/* ==========================================================================
   Header Bar (Top Search & Profile)
   ========================================================================== */
.top-header-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.5rem;
    padding: 0.5rem 0 1.25rem 0;
    border-bottom: 1px solid var(--border-subtle);
    margin-bottom: 1.5rem;
    width: 100%;
    box-sizing: border-box;
}

.top-search-box {
    flex: 1;
    max-width: 720px;
    display: flex;
    align-items: center;
    gap: 10px;
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 8px 14px;
    box-shadow: var(--shadow-xs);
    min-width: 0;
}

.top-search-input {
    width: 100%;
    border: none;
    outline: none;
    font-size: 0.875rem;
    color: var(--text-primary);
    background: transparent;
    font-family: inherit;
    min-width: 0;
}

.top-search-input::placeholder {
    color: var(--text-faint);
}

.top-user-area {
    display: flex;
    align-items: center;
    gap: 12px;
    flex-shrink: 0;
}

.bell-btn {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--text-secondary);
    cursor: pointer;
    position: relative;
    flex-shrink: 0;
}

.bell-badge {
    position: absolute;
    top: 7px;
    right: 8px;
    width: 6px;
    height: 6px;
    background: var(--primary);
    border-radius: 50%;
}

.user-profile-pill {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 4px 10px 4px 4px;
    border-radius: 30px;
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    cursor: pointer;
    white-space: nowrap;
}

.user-avatar-circle {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: #4F46E5;
    color: #FFFFFF;
    font-weight: 600;
    font-size: 0.8rem;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.user-info-text {
    line-height: 1.2;
}

.user-name {
    font-size: 0.825rem;
    font-weight: 600;
    color: var(--text-primary);
}

.user-role {
    font-size: 0.7rem;
    color: var(--text-muted);
}

/* ==========================================================================
   Hero Welcome Banner
   ========================================================================== */
.hero-welcome-wrap {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 1.5rem;
    gap: 1rem;
}

.hero-welcome-title {
    font-size: 1.75rem;
    font-weight: 800;
    color: var(--text-primary);
    letter-spacing: -0.025em;
    margin: 0;
}

.hero-welcome-sub {
    font-size: 0.875rem;
    color: var(--text-muted);
    margin-top: 4px;
}

.hero-date-badge {
    font-size: 0.8rem;
    color: var(--text-muted);
    font-weight: 500;
    white-space: nowrap;
    padding-top: 6px;
}

/* ==========================================================================
   4 Metric Cards (Clean White Rounded with Colored Icon Box)
   ========================================================================== */
.stat-card-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 1.5rem;
}

.stat-card {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 1.25rem;
    box-shadow: var(--shadow-sm);
    display: flex;
    align-items: center;
    gap: 1rem;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    min-width: 0;
    overflow: hidden;
}

.stat-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-md);
}

a.stat-card,
a.stat-card:visited,
a.stat-card:hover,
a.stat-card:active,
a.quick-action-row,
a.quick-action-row:visited,
a.quick-action-row:hover,
a.quick-action-row:active,
a.topic-item,
a.topic-item:visited,
a.topic-item:hover,
a.topic-item:active,
a.list-item-row,
a.list-item-row:visited,
a.list-item-row:hover,
a.list-item-row:active {
    text-decoration: none !important;
    color: inherit !important;
    display: flex;
}

.stat-icon-box {
    width: 44px;
    height: 44px;
    border-radius: var(--radius-md);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.25rem;
    flex-shrink: 0;
}

.stat-icon-blue   { background: #EFF6FF; color: #3B82F6; }
.stat-icon-cyan   { background: #ECFEFF; color: #06B6D4; }
.stat-icon-purple { background: #F5F3FF; color: #8B5CF6; }
.stat-icon-amber  { background: #FFFBEB; color: #F59E0B; }

.stat-info {
    flex: 1;
    min-width: 0;
}

.stat-value {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1.1;
}

.stat-label {
    font-size: 0.8rem;
    color: var(--text-secondary);
    font-weight: 500;
    margin-top: 2px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.stat-growth {
    font-size: 0.725rem;
    color: var(--accent-emerald);
    font-weight: 600;
    margin-top: 4px;
    display: flex;
    align-items: center;
    gap: 2px;
}

/* ==========================================================================
   Query Composer Card ("What would you like to research today?")
   ========================================================================== */
.composer-card {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 1.25rem;
    box-shadow: var(--shadow-sm);
    margin-bottom: 0.75rem;
}

.composer-title {
    font-size: 1rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 0.75rem;
}

.composer-pills-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-top: 0.75rem;
}

.action-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    border-radius: 20px;
    font-size: 0.775rem;
    font-weight: 500;
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    color: var(--text-secondary);
    cursor: pointer;
    transition: all 0.15s ease;
}

.action-pill:hover {
    border-color: var(--primary);
    color: var(--primary);
}

.action-pill.active {
    background: var(--primary-light);
    border-color: var(--primary);
    color: var(--primary);
    font-weight: 600;
}

/* ==========================================================================
   Standard Research Cards & Section Headers
   ========================================================================== */
.section-card {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 1.25rem;
    box-shadow: var(--shadow-sm);
    height: 100%;
    display: flex;
    flex-direction: column;  /* FIXED: was flex-col which is invalid */
    overflow: hidden;
    min-width: 0;
    box-sizing: border-box;
}

.section-card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #F1F5F9;
    flex-shrink: 0;
}

.section-card-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0;
}

.view-all-link {
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--primary);
    text-decoration: none;
    cursor: pointer;
    white-space: nowrap;
}

.view-all-link:hover {
    text-decoration: underline;
}

/* List items inside cards */
.list-item-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 8px 6px;
    border-radius: 8px;
    transition: background-color 0.12s ease;
    min-width: 0;
    overflow: hidden;
}

.list-item-row:hover {
    background-color: var(--bg-muted);
}

.list-item-left {
    display: flex;
    align-items: center;
    gap: 10px;
    overflow: hidden;
    min-width: 0;
    flex: 1;
}

.list-item-text {
    overflow: hidden;
    min-width: 0;
    flex: 1;
}

.list-item-title {
    font-size: 0.825rem;
    font-weight: 600;
    color: var(--text-primary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 100%;
}

.list-item-sub {
    font-size: 0.725rem;
    color: var(--text-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-top: 1px;
}

.list-item-actions {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
}

.pdf-badge {
    font-size: 0.675rem;
    font-weight: 600;
    padding: 2px 6px;
    border-radius: 4px;
    background: var(--primary-light);
    color: var(--primary);
    border: 1px solid var(--primary-border);
    cursor: pointer;
    white-space: nowrap;
}

/* Quick Action Rows inside section-card */
.quick-action-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 9px 8px;
    border-radius: 10px;
    cursor: pointer;
    transition: background 0.15s ease;
    min-width: 0;
    margin-bottom: 2px;
}

.quick-action-row:hover {
    background-color: var(--primary-light);
}

.quick-action-content {
    display: flex;
    align-items: center;
    gap: 10px;
    overflow: hidden;
    min-width: 0;
}

.quick-action-icon {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
}

.qa-icon-blue   { background: #EFF6FF; }
.qa-icon-green  { background: #F0FDF4; }
.qa-icon-purple { background: #F5F3FF; }
.qa-icon-amber  { background: #FFFBEB; }
.qa-icon-pink   { background: #FFF1F2; }

.quick-action-title {
    font-size: 0.825rem;
    font-weight: 600;
    color: var(--text-primary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.quick-action-desc {
    font-size: 0.7rem;
    color: var(--text-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* Topic pill item */
.topic-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 7px 4px;
    font-size: 0.825rem;
    gap: 8px;
    color: var(--text-secondary);
}

.topic-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
    margin-right: 8px;
    flex-shrink: 0;
}

.topic-count {
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text-secondary);
    background: var(--bg-muted);
    padding: 2px 7px;
    border-radius: 12px;
    flex-shrink: 0;
}

/* Sidebar storage card */
.storage-card {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 10px;
    margin-top: 1rem;
}

.storage-bar-wrap {
    background: var(--bg-muted);
    border-radius: 10px;
    height: 6px;
    overflow: hidden;
    margin-top: 6px;
}

.storage-bar-fill {
    background: var(--primary);
    height: 100%;
    width: 12%;
    border-radius: 10px;
}

.free-plan-card {
    background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%);
    border: 1px solid var(--primary-border);
    border-radius: var(--radius-md);
    padding: 12px;
    margin-top: 10px;
    text-align: center;
}

/* ==========================================================================
   Streamlit Native Element Resets for Crisp Light Polish
   ========================================================================== */
div[data-baseweb="input"] {
    background-color: #FFFFFF !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-primary) !important;
    box-shadow: var(--shadow-xs) !important;
}

div[data-baseweb="input"]:focus-within {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12) !important;
}

div[data-baseweb="select"] {
    border-radius: var(--radius-md) !important;
}

/* Prevent Streamlit from rendering field labels with LaTeX-like $ treatment */
[data-testid="stTextInput"] label p,
[data-testid="stTextInput"] label {
    color: var(--text-secondary) !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
}

/* Primary Button */
button[kind="primary"] {
    background-color: var(--primary) !important;
    border: 1px solid var(--primary) !important;
    border-radius: var(--radius-md) !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    box-shadow: 0 1px 2px 0 rgba(37, 99, 235, 0.25) !important;
    transition: all 0.15s ease !important;
}

button[kind="primary"]:hover {
    background-color: var(--primary-hover) !important;
    box-shadow: 0 4px 6px -1px rgba(37, 99, 235, 0.3) !important;
    transform: translateY(-1px) !important;
}

/* Secondary Button */
button[kind="secondary"] {
    background-color: #FFFFFF !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-primary) !important;
    font-weight: 500 !important;
    box-shadow: var(--shadow-xs) !important;
}

button[kind="secondary"]:hover {
    border-color: var(--border-hover) !important;
    background-color: var(--bg-hover) !important;
}

/* Altair chart container cleanup */
[data-testid="stVegaLiteChart"] {
    overflow: hidden !important;
}

/* Streamlit columns min-width fix */
[data-testid="column"] {
    min-width: 0 !important;
}

/* Responsive adjustments */
@media (max-width: 1200px) {
    .stat-card-row {
        grid-template-columns: repeat(2, 1fr) !important;
    }
}
@media (max-width: 640px) {
    .stat-card-row {
        grid-template-columns: 1fr !important;
    }
    .top-header-bar {
        flex-wrap: wrap !important;
    }
}
</style>
"""
