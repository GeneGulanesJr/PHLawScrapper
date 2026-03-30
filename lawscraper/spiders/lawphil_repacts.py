"""LawPhil Republic Acts index and RA HTML pages."""

from __future__ import annotations

import re
from urllib.parse import urldefrag, urlparse

import scrapy
from scrapy.http import Response, TextResponse

from lawscraper.items import LegalDocumentItem
from lawscraper.spiders.visit_state import visited_urls
from lawscraper.utils.html_extract import lawphil_main_html
from lawscraper.utils.text import clean_document_text, html_to_text


class LawphilRepactsSpider(scrapy.Spider):
    name = "lawphil_repacts"
    allowed_domains = ["lawphil.net", "www.lawphil.net"]
    start_urls = ["https://lawphil.net/statutes/repacts/"]

    custom_settings = {
        "DOWNLOAD_DELAY": 0.75,
        "CLOSESPIDER_ITEMCOUNT": 5000,
        "DEPTH_LIMIT": 6,
    }

    _lawphil_hosts = frozenset({"lawphil.net", "www.lawphil.net"})

    _ra_page_re = re.compile(
        r"/statutes/repacts/ra\d{4}/ra_(\d+)_\d+\.html$",
        re.IGNORECASE,
    )

    def parse(self, response: Response, **kwargs):
        if not isinstance(response, TextResponse):
            return
        url = urldefrag(response.url)[0]
        visited = visited_urls(self)
        if url in visited:
            return
        visited.add(url)

        m = self._ra_page_re.search(url)
        if m:
            ra_num = m.group(1)
            body_html = lawphil_main_html(response)
            text = clean_document_text(html_to_text(body_html))
            if len(text) > 200:
                title = self._title(response, ra_num)
                yield LegalDocumentItem(
                    schema_version=1,
                    text=text,
                    title=title,
                    source_url=url,
                    source="lawphil",
                    doc_kind="republic_act",
                    citation_path=f"Republic Act No. {ra_num}",
                    identifier=f"ra-{ra_num}",
                    retrieved_at=None,
                    extra=None,
                )

        for href in response.css("a::attr(href)").getall():
            next_url = urldefrag(response.urljoin(href))[0]
            if next_url.lower().endswith(".pdf") or "/pdf/" in next_url.lower():
                continue
            if not self._is_repacts_url(next_url):
                continue
            if next_url not in visited:
                yield response.follow(next_url, callback=self.parse)

    def _is_repacts_url(self, url: str) -> bool:
        host = urlparse(url).netloc.lower()
        if host not in self._lawphil_hosts:
            return False
        return "/statutes/repacts/" in url

    def _title(self, response: Response, ra_num: str) -> str:
        h = response.css("h1::text, h2::text, h3::text").get()
        if h and "Republic" in h:
            return h.strip()
        return f"Republic Act No. {ra_num}"
