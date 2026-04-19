from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.dell.com"
START_URLS = [
    "https://www.dell.com/en-us/shop",
    "https://www.dell.com/en-us/shop/laptops/scr/laptops",
    "https://www.dell.com/en-us/shop/desktops/scr/desktops",
    "https://www.dell.com/en-us/shop/monitors-monitor-accessories/scr/monitors",
]
USER_AGENT = "Mozilla/5.0 (compatible; lilbro-dell-collector/1.1)"
MAX_DENIALS = 3
TIMEOUT = 20


PRODUCT_HINTS = [
    "/shop/",
    "/p/",
    "laptop",
    "desktop",
    "monitor",
    "alienware",
    "inspiron",
    "xps",
    "latitude",
    "precision",
    "optiplex",
]


HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept-Language": "en-US,en;q=0.9",
}


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    clean = parsed._replace(query="", fragment="")
    return clean.geturl()


def looks_like_product(url: str, title: str) -> bool:
    hay = f"{url} {title}".lower()
    return any(hint in hay for hint in PRODUCT_HINTS)


def extract_image(card) -> str | None:
    img = card.select_one("img")
    if not img:
        return None
    return img.get("src") or img.get("data-src") or img.get("srcset")


def extract_card_products(soup: BeautifulSoup, page_url: str) -> list[dict]:
    products = []
    seen = set()

    candidate_blocks = soup.select("article, .ps, .product, .product-card, [data-testid*='product'], li")
    for block in candidate_blocks:
        link = block.select_one("a[href]")
        if not link:
            continue
        href = link.get("href", "").strip()
        title = link.get_text(" ", strip=True)
        if not href or not title:
            continue
        full_url = urljoin(page_url, href)
        full_url = normalize_url(full_url)
        if "dell.com" not in full_url:
            continue
        if not looks_like_product(full_url, title):
            continue
        if full_url in seen:
            continue
        seen.add(full_url)

        text = block.get_text(" ", strip=True)
        summary = f"{title} is a Dell offering surfaced from the storefront or category pages."
        details = text[:600] if text else "Dell product discovered from category/storefront pages."
        image_url = extract_image(block)
        if image_url:
            image_url = urljoin(page_url, image_url)

        products.append(
            {
                "title": title,
                "summary": summary,
                "details": details,
                "image_url": image_url,
                "source_url": full_url,
            }
        )
    return products


def extract_link_fallback(soup: BeautifulSoup, page_url: str) -> list[dict]:
    products = []
    seen = set()
    for link in soup.select("a[href]"):
        href = link.get("href", "").strip()
        title = link.get_text(" ", strip=True)
        if not href or not title or len(title) < 6:
            continue
        full_url = normalize_url(urljoin(page_url, href))
        if "dell.com" not in full_url:
            continue
        if not looks_like_product(full_url, title):
            continue
        if full_url in seen:
            continue
        seen.add(full_url)
        products.append(
            {
                "title": title,
                "summary": f"{title} is a Dell product or product-related offering discovered from link analysis.",
                "details": "Fallback extraction from Dell page links. Rich specs may require a deeper product-page parser later.",
                "image_url": None,
                "source_url": full_url,
            }
        )
    return products


def collect_products(limit: int = 5) -> tuple[str, list[dict]]:
    denial_count = 0
    collected_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    gathered = []
    seen_urls = set()

    session = requests.Session()
    session.headers.update(HEADERS)

    for start_url in START_URLS:
        try:
            response = session.get(start_url, timeout=TIMEOUT)
            if response.status_code >= 400:
                denial_count += 1
                if denial_count >= MAX_DENIALS:
                    break
                continue
            response.raise_for_status()
        except Exception:
            denial_count += 1
            if denial_count >= MAX_DENIALS:
                break
            continue

        soup = BeautifulSoup(response.text, "html.parser")
        candidates = extract_card_products(soup, start_url)
        if not candidates:
            candidates = extract_link_fallback(soup, start_url)

        for item in candidates:
            if item["source_url"] in seen_urls:
                continue
            seen_urls.add(item["source_url"])
            gathered.append(item)
            if len(gathered) >= limit:
                return collected_at, gathered[:limit]

    return collected_at, gathered[:limit]
