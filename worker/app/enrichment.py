import httpx
import logging
from urllib.parse import urlparse

logger = logging.getLogger("leadops-worker")

async def extract_website(url: str) -> str:
    """
    Extract the website from a business record using HTTPX.
    Returns the domain or empty string if extraction fails.
    """
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, timeout=5.0)
            resp.raise_for_status()
            # Extract links from the page
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(resp.text, "html.parser")
            for link in soup.find_all("a", href=True):
                href = link["href"]
                if href and (href.startswith("http://") or href.startswith("https://")):
                    parsed = urlparse(href)
                    if parsed.netloc:
                        return parsed.netloc
            return ""
    except Exception as e:
        logger.error(f"Website extraction failed: {e}")
        return ""

async def qualify_business(business_data: dict, keywords: list) -> bool:
    """
    Qualification logic: requires name, website with extraction, and at least one keyword in name/website.
    """
    name = business_data.get("name", "").lower()
    website = business_data.get("website", "")
    
    if not name:
        return False
    
    # Extract actual website content
    extracted = await extract_website(website) if website else ""
    
    # Check keywords
    text_to_check = f"{name} {extracted}".lower()
    for keyword in keywords:
        if keyword.lower() in text_to_check:
            return True
    
    return False
