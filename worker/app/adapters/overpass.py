import httpx
import logging

logger = logging.getLogger("leadops-worker")

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

def discover_businesses(city: str, category: str, timeout: float = 30.0) -> list:
    """
    Query Overpass API for businesses in a given city and category.
    """
    query = f"""
    [out:json][timeout:25];
    area[name="{city}"]->.searchArea;
    (
      node["amenity"="{category}"](area.searchArea);
      way["amenity"="{category}"](area.searchArea);
      relation["amenity"="{category}"](area.searchArea);
    );
    out body;
    >;
    out skel qt;
    """
    
    try:
        response = httpx.post(OVERPASS_URL, data={"data": query}, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        
        elements = data.get("elements", [])
        results = []
        
        for el in elements:
            tags = el.get("tags", {})
            if "name" in tags:
                results.append({
                    "osm_id": str(el.get("id")),
                    "osm_type": el.get("type"),
                    "name": tags.get("name"),
                    "category": tags.get("amenity") or category,
                    "website": tags.get("website") or tags.get("contact:website"),
                    "phone": tags.get("phone") or tags.get("contact:phone"),
                    "address": {
                        "street": tags.get("addr:street"),
                        "housenumber": tags.get("addr:housenumber"),
                        "city": tags.get("addr:city") or city,
                        "postcode": tags.get("addr:postcode")
                    },
                    "latitude": el.get("lat"),
                    "longitude": el.get("lon")
                })
        return results
    except Exception as e:
        logger.error(f"Overpass discovery failed: {e}")
        return []
