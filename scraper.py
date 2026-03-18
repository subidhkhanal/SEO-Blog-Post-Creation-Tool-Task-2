from curl_cffi import requests as curl_requests
from bs4 import BeautifulSoup
import json
import os


def scrape_flipkart_products(query: str) -> list[dict]:
    """
    Scrapes Flipkart search results for a given query using curl_cffi
    to bypass bot detection via browser TLS fingerprint impersonation.
    Returns list of products. Each product dict:
    {
        "name": str,
        "price": str,
        "rating": str or None,
        "store": str,
        "image_url": str or None,
        "link": str or None
    }
    Falls back to fallback_data.json if scrape fails.
    """
    products = []

    url = f"https://www.flipkart.com/search?q={query}"

    try:
        response = curl_requests.get(url, impersonate="chrome", timeout=20)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        import re

        # Flipkart uses different layouts per category.
        # Strategy: find product card containers from the grid, extract one product per card.
        grid = soup.select("div.QSCKDh.dLgFEE > div")

        seen_names = set()
        for card in grid:
            link_el = card.select_one('a[href*="/p/"]')
            if not link_el:
                continue

            href = link_el.get("href", "")

            # Extract name: try known class selectors, then fall back to link text
            name = None
            for cls in ["pIpigb", "k7wcnx", "wjcEIp", "s1Q9rs", "KzDlHZ"]:
                el = card.select_one(f"a.{cls}, div.{cls}, span.{cls}")
                if el:
                    name = el.get_text(strip=True)
                    break
            if not name:
                name = link_el.get_text(strip=True)
            # Clean up name
            if name:
                if name.startswith("Add to Compare"):
                    name = name[len("Add to Compare"):]
                name = re.split(r'\d+\.\d.*?Rating', name)[0].strip()
                if len(name) > 150:
                    name = name[:150]

            if not name or name in seen_names:
                continue
            seen_names.add(name)

            # Extract price
            price = None
            for cls in ["hZ3P6w", "Nx9bqj", "_30jeq3", "hl05eU"]:
                el = card.select_one(f"div.{cls}")
                if el:
                    price = el.get_text(strip=True)
                    break

            # Extract rating
            rating = None
            for cls in ["MKiFS6", "XQDdHH", "_3LWZlK"]:
                el = card.select_one(f"div.{cls}")
                if el:
                    rating = el.get_text(strip=True)
                    break

            # Extract image
            image_url = None
            img = card.select_one("img[src*='rukminim']")
            if img:
                image_url = img.get("src")

            # Build full link
            full_link = "https://www.flipkart.com" + href if href.startswith("/") else href

            if name and price:
                products.append({
                    "name": name,
                    "price": price,
                    "rating": rating,
                    "store": "Flipkart",
                    "image_url": image_url,
                    "link": full_link,
                })

            if len(products) >= 10:
                break

    except Exception as e:
        print(f"[scraper] Flipkart scrape failed: {type(e).__name__}: {e}")
        products = []

    # Fallback to cached data if no products scraped
    if not products:
        products = _load_fallback_data()

    return products


def _load_fallback_data() -> list[dict]:
    """Load cached product data from fallback_data.json."""
    fallback_path = os.path.join(os.path.dirname(__file__), "fallback_data.json")
    try:
        with open(fallback_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
