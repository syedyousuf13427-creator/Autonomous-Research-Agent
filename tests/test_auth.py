from __future__ import annotations
import uuid
import httpx
import pytest
from backend.config import settings

@pytest.mark.asyncio
async def test_registration_login_cookie_and_protected_api(async_client: httpx.AsyncClient, monkeypatch):
    monkeypatch.setattr(settings, "auth_required", True)
    monkeypatch.setattr(settings, "auth_secret_key", "a" * 64)
    email = f"{uuid.uuid4().hex}@example.test"
    response = await async_client.post("/auth/register", json={
        "full_name": "Research User", "email": email, "password": "A-secure-passphrase-123"
    })
    assert response.status_code == 200
    cookie = response.headers.get("set-cookie", "")
    assert "httponly" in cookie.lower()
    assert "research_agent_session" in cookie
    assert (await async_client.get("/auth/me")).json()["user"]["email"] == email
    assert (await async_client.get("/sessions")).status_code == 200
    await async_client.post("/auth/logout")
    assert (await async_client.get("/sessions")).status_code == 401

@pytest.mark.asyncio
async def test_research_sessions_are_isolated_between_accounts(async_client: httpx.AsyncClient, monkeypatch):
    monkeypatch.setattr(settings, "auth_required", True)
    monkeypatch.setattr(settings, "auth_secret_key", "b" * 64)
    first = f"{uuid.uuid4().hex}@example.test"
    second = f"{uuid.uuid4().hex}@example.test"
    password = "Another-secure-passphrase-456"
    await async_client.post("/auth/register", json={"full_name":"First User","email":first,"password":password})
    created = await async_client.post("/research", json={"query":"Private research topic","mock":True})
    assert created.status_code == 200
    session_id = created.json()["session_id"]
    await async_client.post("/auth/logout")
    await async_client.post("/auth/register", json={"full_name":"Second User","email":second,"password":password})
    assert (await async_client.get("/sessions")).json()["count"] == 0
    assert (await async_client.get(f"/research/{session_id}")).status_code == 404
