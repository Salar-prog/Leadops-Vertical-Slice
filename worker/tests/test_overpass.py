import pytest
import respx
from httpx import Response
from app.adapters.overpass import discover_businesses

@respx.mock
def test_discover_businesses_success():
    # Mock Overpass API response
    mock_response = {
        "elements": [
            {
                "type": "node",
                "id": 12345,
                "lat": 19.076,
                "lon": 72.877,
                "tags": {
                    "name": "Test Cafe",
                    "amenity": "cafe",
                    "website": "http://testcafe.com",
                    "phone": "+91 1234567890",
                    "addr:city": "Mumbai"
                }
            }
        ]
    }
    
    overpass_route = respx.post("https://overpass-api.de/api/interpreter").respond(json=mock_response)
    
    results = discover_businesses("Mumbai", "cafe")
    
    assert overpass_route.called
    assert len(results) == 1
    assert results[0]["name"] == "Test Cafe"
    assert results[0]["osm_id"] == "12345"
    assert results[0]["website"] == "http://testcafe.com"
