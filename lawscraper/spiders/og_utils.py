"""Shared helpers for Official Gazette HTML parsing."""

from __future__ import annotations

import re
from urllib.parse import urlparse

from scrapy.http import Response

from lawscraper.utils.text import clean_document_text, html_to_text


def is_official_gazette_url(url: str) -> bool:
    host = urlparse(url).netloc.lower()
    return host.endswith("officialgazette.gov.ph")


def extract_main_html_fragment(response: Response) -> str:
    """Return raw HTML for main content region (best-effort for WP-style pages)."""
    selectors = (
        "article div.entry-content",
        "div.entry-content",
        "article .entry-content",
        "div.post-content",
        "article",
        "main",
        "div.content",
    )
    for sel in selectors:
        frag = response.css(sel).get()
        if frag and len(frag) > 200:
            return frag
    return response.css("body").get() or ""


def extract_title(response: Response) -> str:
    t = response.css("h1.entry-title::text, h1::text, title::text").get()
    if t:
        return t.strip()
    return (urlparse(response.url).path or "").strip("/").replace("-", " ").title()


def page_text(response: Response) -> str:
    frag = extract_main_html_fragment(response)
    return clean_document_text(html_to_text(frag))


def constitution_follow_url(url: str) -> bool:
    if not is_official_gazette_url(url):
        return False
    low = url.lower()
    return "/constitutions/" in low and "1987" in low


def law_discovery_url(url: str) -> bool:
    """Follow links for crawling the laws section (not constitution-specific)."""
    if not is_official_gazette_url(url):
        return False
    path = urlparse(url).path.lower()
    if path.endswith((".pdf", ".jpg", ".jpeg", ".png", ".gif", ".css", ".js", ".xml")):
        return False
    if "/wp-" in path or path.endswith("/feed") or "/feed/" in path:
        return False
    low = url.lower()
    return "/laws" in low or "/issuances" in low


def looks_like_law_detail(url: str) -> bool:
    if not is_official_gazette_url(url):
        return False
    low = url.lower().rstrip("/")
    if low.endswith("/laws") or low.endswith("officialgazette.gov.ph"):
        return False
    if "/constitutions/" in low:
        return False
    if "/laws/" in low:
        return True
    return bool(
        re.search(
            r"/(republic-act|batas-pambansa|executive-order|presidential-decree|"
            r"proclamation|administrative-order|memorandum-order|issuances)/",
            low,
        )
    )
