"""
backend/config.py
Centralised settings loaded from .env / environment variables.
Uses pydantic-settings so every value is typed and validated at startup.
"""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_env: str = "development"
    log_level: str = "INFO"
    auth_required: bool = True
    auth_secret_key: str = ""
    frontend_url: str = "http://localhost:3000"
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_starttls: bool = True

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/research.db"

    # LLM — optional at startup; required when MOCK_MODE=false
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    gemini_api_key: str = ""                # Google Gemini (google-genai SDK)
    gemini_model: str = "gemini-3.8-flash"  # default Gemini model
    llm_model: str = "gemini-3.8-flash"     # active model; prefix determines provider
    llm_timeout_s: float = 30.0

    # Web search — optional at startup; required when MOCK_MODE=false
    tavily_api_key: str = ""
    serper_api_key: str = ""               # fallback search provider
    github_token: str = ""                 # optional token for public repository audit rate limits

    # Mock mode — skip real API calls when True
    mock_mode: bool = True

    # ── LangGraph workflow tuning ─────────────────────────────────────────
    # Hard cap on search→extract→gap feedback loops
    max_search_iterations: int = 3
    # Minimum number of LLM-verified evidence chunks needed before reporting
    min_verified_evidence: int = 2
    # Maximum subtasks the planner may generate
    max_subtasks: int = 5
    # Max web results fetched per subtask per iteration
    results_per_subtask: int = 3

    # ── Retrieval ─────────────────────────────────────────────────────────
    embedding_model_name: str = "all-MiniLM-L6-v2"
    faiss_index_path: str = "data/faiss.index"
    faiss_top_k: int = 5

    # Frontend → backend URL (used by Streamlit)
    backend_url: str = "http://localhost:8000"


# Singleton — import this everywhere
settings = Settings()
