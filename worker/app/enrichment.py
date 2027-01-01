import httpx
import logging
from urllib.parse import urlparse

logger = logging.getLogger("leadops-worker")


async def extract_website(url: str) -> str:
    """
    Extract the website from a business record using HTTPX.
    First tries direct HTTP fetch, then falls back to Obscura (headless browser)
    if the direct fetch fails or returns no useful links.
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
            # No useful links found, fall back to Obscura
            return await _extract_with_obscura(url)
    except Exception as e:
        logger.error(f"Website extraction failed: {e}")
        # Fall back to Obscura on failure
        return await _extract_with_obscura(url)


async def _extract_with_obscura(url: str) -> str:
    """
    Fallback extraction using Obscura headless browser.
    Attempts to fetch the page and extract links using a browser render.
    """
    try:
        import subprocess
        result = subprocess.run(
            ["obscura", "fetch", url, "--dump", "links"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if result.returncode == 0 and result.stdout.strip():
            # Parse the links output from obscura
            for line in result.stdout.strip().split("\n"):
                line = line.strip()
                if line.startswith("http://") or line.startswith("https://"):
                    parsed = urlparse(line)
                    if parsed.netloc:
                        return parsed.netloc
    except FileNotFoundError:
        logger.warning("Obscura binary not found; skipping fallback")
    except Exception as e:
        logger.error(f"Obscura fallback failed: {e}")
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