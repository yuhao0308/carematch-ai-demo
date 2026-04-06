"""Shared test fixtures. Mocks Ollama so tests never hit the real LLM."""

import pytest
from unittest.mock import patch, AsyncMock


@pytest.fixture(autouse=True)
def _mock_ollama():
    """Mock ollama.AsyncClient so tests use fallback (no real LLM calls)."""
    mock_client = AsyncMock()
    mock_client.chat.side_effect = ConnectionError("Ollama not available in tests")
    with patch("ollama.AsyncClient", return_value=mock_client):
        yield
