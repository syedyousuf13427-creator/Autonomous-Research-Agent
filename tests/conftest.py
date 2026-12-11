"""
tests/conftest.py
Shared test fixtures for the Autonomous Research Agent test suite.
"""
from __future__ import annotations

from pathlib import Path
from typing import AsyncGenerator

import aiosqlite
import httpx
import pytest
import pytest_asyncio

from backend.main import app, _sessions
from backend.config import settings

# Existing integration tests cover the unauthenticated API contract; dedicated auth tests enable the guard.
settings.auth_required = False


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[httpx.AsyncClient, None]:
    """Async HTTP test client for the FastAPI backend using ASGI transport."""
    # ASGITransport does not start FastAPI lifespan automatically. Run it so
    # the same database migrations used by uvicorn are applied during tests.
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
        ) as client:
            yield client


@pytest.fixture(autouse=True)
def reset_in_memory_sessions():
    """Ensure in-memory sessions dictionary is isolated between tests."""
    _sessions.clear()
    yield
    _sessions.clear()


@pytest_asyncio.fixture
async def temp_db(tmp_path: Path) -> AsyncGenerator[aiosqlite.Connection, None]:
    """Provide an isolated, schema-migrated SQLite DB connection for testing."""
    db_file = tmp_path / "test_research.db"
    ddl_001 = Path("migrations/001_init.sql").read_text(encoding="utf-8")
    
    async with aiosqlite.connect(db_file) as conn:
        conn.row_factory = aiosqlite.Row
        await conn.executescript(ddl_001)
        await conn.commit()
        yield conn
