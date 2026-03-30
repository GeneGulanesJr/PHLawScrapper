"""LawPhil Philippine Constitution HTML under /consti/ (mirror / supplement to OG)."""

from __future__ import annotations

import re
from urllib.parse import urldefrag, urlparse

import scrapy
from scrapy.http import Response, TextResponse

from lawscraper.items import LegalDocumentItem
from lawscraper.spiders.visit_state import visited_urls
from lawscraper.utils.html_extract import lawphil_main_html
from lawscraper.utils.text import clean_document_text, html_to_text


class LawphilConstiSpider(scrapy.Spider):
    name = "lawphil_consti"
    allowed_domains = ["lawphil.net", "www.lawphil.net"]
    start_urls = ["https://lawphil.net/consti/constitu.html"]

    custom_settings = {
        "DOWNLOAD_DELAY": 0.75,
        "CLOSESPIDER_ITEMCOUNT": 500,
        "DEPTH_LIMIT": 6,
    }

    _lawphil_hosts = frozenset({"lawphil.net", "www.lawphil.net"})
    _hub_paths = frozenset(
        {
            "/consti/constitu.html",
            "/consti/constitu.htm",
        }
    )

    def parse(self, response: Response, **kwargs):
        if not isinstance(response, TextResponse):
            return
        url = urldefrag(response.url)[0]
        visited = visited_urls(self)
        if url in visited:
            return
        visited.add(url)

        path = urlparse(url).path.lower().rstrip("/") or "/"
        if path not in self._hub_paths:
            body_html = lawphil_main_html(response)
            text = clean_document_text(html_to_text(body_html))
            if len(text) > 400:
                title = self._title(response)
                slug = self._slug_from_url(url)
                yield LegalDocumentItem(
                    schema_version=1,
                    text=text,
                    title=title,
                    source_url=url,
                    source="lawphil",
                    doc_kind="constitution",
                    citation_path=f"LawPhil Constitution > {title}",
                    identifier=f"lawphil-consti-{slug}",
                    retrieved_at=None,
                    extra=None,
                )

        for href in response.css("a::attr(href)").getall():
            next_url = urldefrag(response.urljoin(href))[0]
            if next_url.lower().endswith(".pdf") or "/pdf/" in next_url.lower():
                continue
            if not self._is_consti_url(next_url):
                continue
            if next_url not in visited:
                yield response.follow(next_url, callback=self.parse)

    def _is_consti_url(self, url: str) -> bool:
        host = urlparse(url).netloc.lower().split(":")[0]
        if host not in self._lawphil_hosts:
            return False
        low = url.lower()
        if "/consti/" not in low:
            return False
        if not re.search(r"\.(html|htm|php)(\?.*)?$", low):
            return False
        return True

    def _title(self, response: Response) -> str:
        h = response.css("h1::text, h2::text, h3::text").get()
        if h:
            t = h.strip()
            if len(t) > 5:
                return t[:500]
        t = response.css("title::text").get() or ""
        t = re.sub(r"\s+", " ", t).strip()
        return t[:500] if t else response.url

    def _slug_from_url(self, url: str) -> str:
        slug = re.sub(r"^https?://[^/]+", "", url).strip("/")
        slug = re.sub(r"[^a-zA-Z0-9]+", "-", slug).strip("-").lower()
        return (slug or "doc")[:180]
