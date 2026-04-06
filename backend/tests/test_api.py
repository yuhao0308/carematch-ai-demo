"""Tests for FastAPI endpoints."""

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from api.main import app


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_seed_data(client):
    resp = await client.get("/api/v1/data/seed")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["clients"]) == 23
    assert len(data["caregivers"]) == 50
    assert "events" in data
    assert len(data["events"]) > 0


@pytest.mark.asyncio
async def test_generate_match(client):
    resp = await client.post("/api/v1/match/generate", json={
        "client_id": "client_001",
        "requested_date": "2026-04-06",
        "requested_shift": "MORNING",
        "care_level": "HHA",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "success"
    assert data["processing_time_ms"] >= 0
    assert len(data["matches"]) <= 3
    assert data["context_id"] is not None
    # Verify Proximity Trap: cg_001 not in matches
    match_ids = [m["caregiver"]["id"] for m in data["matches"]]
    assert "cg_001" not in match_ids
    # Each match should have an explanation (fallback if no API key)
    for m in data["matches"]:
        assert m["explanation"] is not None


@pytest.mark.asyncio
async def test_generate_match_invalid_client(client):
    resp = await client.post("/api/v1/match/generate", json={
        "client_id": "nonexistent",
        "requested_date": "2026-04-06",
        "requested_shift": "MORNING",
        "care_level": "HHA",
    })
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_admin_reset(client):
    resp = await client.post("/api/v1/admin/reset")
    assert resp.status_code == 200
    assert resp.json()["status"] == "reset_complete"


@pytest.mark.asyncio
async def test_query_missing_context(client):
    resp = await client.post("/api/v1/match/query", json={
        "match_context_id": "nonexistent",
        "question": "Why?",
    })
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_query_after_match(client):
    """Generate a match, then query about it."""
    # First generate
    gen_resp = await client.post("/api/v1/match/generate", json={
        "client_id": "client_003",
        "requested_date": "2026-04-06",
        "requested_shift": "MORNING",
        "care_level": "HHA",
    })
    context_id = gen_resp.json()["context_id"]

    # Then query
    query_resp = await client.post("/api/v1/match/query", json={
        "match_context_id": context_id,
        "question": "Why was this caregiver chosen?",
    })
    assert query_resp.status_code == 200
    data = query_resp.json()
    assert data["status"] == "success"
    assert len(data["answer"]) > 0
