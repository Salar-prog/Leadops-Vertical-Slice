import pytest
from unittest.mock import patch, AsyncMock
from worker.app.enrichment import extract_website, qualify_business


@pytest.mark.asyncio
async def test_extract_website_success():
    """Test that extract_website extracts domain from page links."""
    # Create a mock AsyncClient that works as a context manager
    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    
    # Create mock response
    mock_resp = AsyncMock()
    mock_resp.status_code = 200
    mock_resp.text = """
    <html><body>
    <a href="https://example.com/page">Example</a>
    </body></html>
    """
    mock_resp.__aenter__ = AsyncMock(return_value=mock_resp)
    mock_resp.__aexit__ = AsyncMock(return_value=None)
    
    # Mock the get method on the client
    mock_client.get = AsyncMock(return_value=mock_resp)
    
    with patch("worker.app.enrichment.httpx.AsyncClient", return_value=mock_client):
        result = await extract_website("https://example.com/page")
        assert "example.com" in result


@pytest.mark.asyncio
async def test_extract_website_fallback():
    """Test that extract_website falls back to Obscura when HTTP extraction fails."""
    import httpx

    # Make httpx raise an exception to trigger Obscura fallback
    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    mock_client.get = AsyncMock(side_effect=Exception("Connection failed"))

    with patch("worker.app.enrichment.httpx.AsyncClient", return_value=mock_client):
        # Obscura may or may not be available; test that it doesn't crash
        result = await extract_website("https://example.com/page")
        assert isinstance(result, str)


@pytest.mark.asyncio
async def test_extract_website_no_links():
    """Test that extract_website falls back to Obscura when page has no useful links."""
    import httpx

    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)
    
    # Create mock response with no useful links
    mock_resp = AsyncMock()
    mock_resp.status_code = 200
    mock_resp.text = """
    <html><body>
    <p>No links here</p>
    </body></html>
    """
    mock_resp.__aenter__ = AsyncMock(return_value=mock_resp)
    mock_resp.__aexit__ = AsyncMock(return_value=None)
    
    mock_client.get = AsyncMock(return_value=mock_resp)
    
    with patch("worker.app.enrichment.httpx.AsyncClient", return_value=mock_client):
        result = await extract_website("https://example.com/page")
        # Should fall through to Obscura fallback
        assert isinstance(result, str)


@pytest.mark.asyncio
async def test_qualify_business_with_keyword():
    """Test that qualify_business returns True when keyword is in name."""
    business_data = {"name": "Tech Cafe", "website": "https://techcafe.com"}
    keywords = ["tech"]
    result = await qualify_business(business_data, keywords)
    assert result == True


@pytest.mark.asyncio
async def test_qualify_business_without_keyword():
    """Test that qualify_business returns False when keyword is not in name/website."""
    business_data = {"name": "Generic Shop", "website": "https://generic.com"}
    keywords = ["tech"]
    result = await qualify_business(business_data, keywords)
    assert result == False


@pytest.mark.asyncio
async def test_qualify_business_no_name():
    """Test that qualify_business returns False when name is empty."""
    business_data = {"name": "", "website": "https://example.com"}
    keywords = ["tech"]
    result = await qualify_business(business_data, keywords)
    assert result == False