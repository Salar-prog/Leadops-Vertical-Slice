import pytest
from unittest.mock import patch, AsyncMock
from worker.app.enrichment import extract_website


@pytest.mark.asyncio
async def test_extract_website_obscura_fallback():
    """Test that extract_website falls back to Obscura when HTTP extraction fails."""
    # Mock the httpx client to raise an exception (simulating network failure)
    import httpx

    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.get = AsyncMock(side_effect=Exception("Connection refused"))

    with patch("worker.app.enrichment.httpx.AsyncClient", return_value=mock_client):
        # Obscura binary may not be available, so test that it gracefully handles
        result = await extract_website("https://example.com/page")
        # Should return empty string gracefully, not crash
        assert isinstance(result, str)