"""ChanRobles legal indexes and codal/statute HTML pages (legal-first seeds)."""

from __future__ import annotations

import re
from urllib.parse import urldefrag, urlparse

import scrapy
from scrapy.http import Response, TextResponse

from lawscraper.items import LegalDocumentItem
from lawscraper.spiders.visit_state import visited_urls
from lawscraper.utils.html_extract import chanrobles_main_html
from lawscraper.utils.text import clean_document_text, html_to_text


class ChanRoblesCodalsSpider(scrapy.Spider):
    name = "chanrobles_codals"
    allowed_domains = ["chanrobles.com", "laws.chanrobles.com", "www.chanrobles.com"]
    start_urls = [
        "https://chanrobles.com/otherlaws.htm",
        "https://laws.chanrobles.com/republicacts",
    ]

    custom_settings = {
        "DOWNLOAD_DELAY": 1.0,
        "CLOSESPIDER_ITEMCOUNT": 5000,
        "DEPTH_LIMIT": 6,
    }

    _allowed_hosts = frozenset(
        {"chanrobles.com", "www.chanrobles.com", "laws.chanrobles.com"}
    )

    _skip_substrings = (
        "facebook.com",
        "twitter.com",
        "linkedin.com",
        "mailto:",
        "javascript:",
        "google.com",
        "/cdn-cgi/",
    )

    def parse(self, response: Response, **kwargs):
        if not isinstance(response, TextResponse):
            return
        url = urldefrag(response.url)[0]
        visited = visited_urls(self)
        if url in visited:
            return
        visited.add(url)

        if self._should_emit_document(url, response):
            body_html = chanrobles_main_html(response)
            text = clean_document_text(html_to_text(body_html))
            if len(text) > 800:
                title = self._title(response)
                doc_kind = (
                    "republic_act_mirror"
                    if "laws.chanrobles.com" in url
                    and "republicacts" in url.lower()
                    else "code"
                )
                yield LegalDocumentItem(
                    schema_version=1,
                    text=text,
                    title=title,
                    source_url=url,
                    source="chan_robles",
                    doc_kind=doc_kind,
                    citation_path=f"ChanRobles > {title}",
                    identifier=self._identifier(url),
                    retrieved_at=None,
                    extra=None,
                )

        for href in response.css("a::attr(href)").getall():
            next_url = urldefrag(response.urljoin(href))[0]
            if next_url in visited:
                continue
            if self._follow_url(next_url):
                yield response.follow(next_url, callback=self.parse)

    def _follow_url(self, url: str) -> bool:
        low = url.lower()
        if any(s in low for s in self._skip_substrings):
            return False
        host = urlparse(url).netloc.lower().split(":")[0]
        if host not in self._allowed_hosts:
            return False
        if re.search(r"\.(css|js|jpg|jpeg|png|gif|svg|ico|zip)(\?|$)", low):
            return False
        return bool(
            re.search(r"\.(htm|html|php)(\?.*)?$", low, re.I)
            or re.search(
                r"laws\.chanrobles\.com/[^/?]+\.php", low, re.I
            )
        )

    def _should_emit_document(self, url: str, response: Response) -> bool:
        low = url.lower()
        if "cralaw" in low or "/usa/" in low:
            return False
        if low.endswith("otherlaws.htm") or low.rstrip("/").endswith("republicacts"):
            return False
        if "republicacts.php" in low and "id=" in low:
            return True
        if re.search(
            r"(civilcode|penalcode|laborcode|familycode|administrativecode|"
            r"republicact|presidential|batas|commonwealth|electioncode)",
            low,
        ):
            return True
        parsed = urlparse(url)
        parts = [p for p in parsed.path.strip("/").split("/") if p]
        if len(parts) < 2:
            return False
        return ".htm" in low or ".html" in low or ".php" in low

    def _title(self, response: Response) -> str:
        t = response.css("title::text").get() or ""
        t = re.sub(r"\s+", " ", t).strip()
        return t[:500] if t else response.url

    def _identifier(self, url: str) -> str:
        slug = re.sub(r"^https?://[^/]+", "", url).strip("/")
        slug = re.sub(r"[^a-zA-Z0-9]+", "-", slug).strip("-").lower()
        return f"chanrobles-{slug[:180]}"
