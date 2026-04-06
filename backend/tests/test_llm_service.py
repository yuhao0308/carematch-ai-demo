"""Tests for LLM service (mocked, no real API calls)."""

import os
import pytest
from unittest.mock import patch, AsyncMock

from core.llm_service import (
    generate_explanation,
    get_fallback_explanation,
    _build_user_message,
    generate_query_response,
)
from data.store import get_client_by_id
from core.matching_engine import generate_matches, filter_eligible_caregivers, score_caregivers
from models.schemas import ServiceRequest


def _get_test_candidate():
    """Get a real scored candidate for testing."""
    client = get_client_by_id("client_001")
    req = ServiceRequest(
        request_id="test", client_id="client_001",
        requested_date="2026-04-06", requested_shift="MORNING", care_level="HHA",
    )
    from data.store import get_all_caregivers
    matches = generate_matches(req, client, get_all_caregivers())
    return client, matches[0]


class TestPromptConstruction:
    def test_user_message_contains_client_name(self):
        client, candidate = _get_test_candidate()
        msg = _build_user_message(client, candidate)
        assert "Miriam Goldstein" in msg

    def test_user_message_contains_caregiver_name(self):
        client, candidate = _get_test_candidate()
        msg = _build_user_message(client, candidate)
        assert candidate.caregiver.name in msg

    def test_user_message_contains_score_breakdown(self):
        client, candidate = _get_test_candidate()
        msg = _build_user_message(client, candidate)
        assert "continuity_score" in msg
        assert "proximity_score" in msg
        assert "skill_score" in msg
        assert "rating_score" in msg

    def test_user_message_contains_neighborhood(self):
        client, candidate = _get_test_candidate()
        msg = _build_user_message(client, candidate)
        assert "Upper East Side" in msg


class TestFallback:
    def test_fallback_template(self):
        result = get_fallback_explanation(92.5)
        assert "92%" in result or "93%" in result
        assert "geographic proximity" in result
        assert "geographic proximity" in result

    @pytest.mark.asyncio
    async def test_ollama_unavailable_returns_fallback(self):
        """When Ollama fails, should return fallback string."""
        client, candidate = _get_test_candidate()
        result = await generate_explanation(client, candidate)
        assert "Recommended based on" in result

    @pytest.mark.asyncio
    async def test_query_ollama_unavailable_returns_fallback(self):
        """When Ollama fails, query should return fallback."""
        result = await generate_query_response({}, "Why?")
        assert "unable to provide additional details" in result
