import pytest
import respx
from httpx import Response
from worker.app.enrichment import extract_website, qualify_business

@respx.mock
async def test_extract_website_success():
    mock_html = """
    <html><body>
    <a href="https://example.com/page">Example</a>
    <a href="https://test.com">Test</a>
    </body></html>
    """
    respx.get("https://example.com/page").respond(
        text=mock_html,
        status_code=200
    )
    
    result = await extract_website("https://example.com/page")
    assert "example.com" in result

@respx.mock
async def test_qualify_business_with_keyword():
    # Test qualification with keyword in business name
    business_data = {"name": "Tech Cafe", "website": "https://techcafe.com"}
    keywords = ["tech"]
    result = await qualify_business(business_data, keywords)
    assert result == True

@respx.mock
async def test_qualify_business_without_keyword():
    business_data = {"name": "Generic Shop", "website": "https://generic.com"}
    keywords = ["tech"]
    result = await qualify_business(business_data, keywords)
    assert result == False
