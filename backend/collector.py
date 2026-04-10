from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

DELL_URL = "https://www.dell.com/en-us/shop"
USER_AGENT = "Mozilla/5.0 (compatible; lilbro-dell-collector/1.0)"
MAX_DENIALS = 3


def collect_products(limit: int = 5) -> tuple[str, list[dict]]:
    denial_count = 0
    collected_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    products = []

    try:
        response = requests.get(DELL_URL, headers={"User-Agent": USER_AGENT}, timeout=20)
        if response.status_code >= 400:
            denial_count += 1
        response.raise_for_status()
    except Exception:
        denial_count += 1
        if denial_count >= MAX_DENIALS:
            return collected_at, []
        return collected_at, []

    soup = BeautifulSoup(response.text, "html.parser")
    links = soup.select("a")
    seen = set()

    for link in links:
        href = link.get("href") or ""
        text = link.get_text(" ", strip=True)
        if not href or not text:
            continue
        if href.startswith("/"):
            full_url = urljoin(DELL_URL, href)
        else:
            full_url = href
        if "dell.com" not in full_url:
            continue
        if full_url in seen:
            continue
        seen.add(full_url)
        if len(text) < 8:
            continue

        products.append(
            {
                "title": text,
                "summary": f"{text} appears to be a Dell product or product-related offering discovered from Dell's storefront.",
                "details": "Initial collection pass from Dell storefront. A richer product extractor can be added later for specs, pricing, and category metadata.",
                "image_url": None,
                "source_url": full_url,
            }
        )
        if len(products) >= limit:
            break

    return collected_at, products[:limit]
