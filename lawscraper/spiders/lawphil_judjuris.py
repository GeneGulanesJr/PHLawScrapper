"""LawPhil Philippine jurisprudence under /judjuris/ (G.R., A.M., A.C., etc.)."""

from __future__ import annotations

import re
from urllib.parse import urldefrag, urlparse

import scrapy
from scrapy.http import Response, TextResponse

from lawscraper.items import LegalDocumentItem
from lawscraper.spiders.visit_state import visited_urls
from lawscraper.utils.html_extract import lawphil_main_html
from lawscraper.utils.text import clean_document_text, html_to_text


class LawphilJudjurisSpider(scrapy.Spider):
    name = "lawphil_judjuris"
    allowed_domains = ["lawphil.net", "www.lawphil.net"]
    start_urls = ["https://lawphil.net/judjuris/judjuris.html"]

    custom_settings = {
        "DOWNLOAD_DELAY": 0.75,
        "CLOSESPIDER_ITEMCOUNT": 5000,
        "DEPTH_LIMIT": 10,
    }

    _lawphil_hosts = frozenset({"lawphil.net", "www.lawphil.net"})
    _decision_path_re = re.compile(
        r"/judjuris/juri\d{4}/[a-z]{3}\d{4}/(gr|am|ac|bm|um)_[^/]+\.html$",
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

        if self._decision_path_re.search(url):
            body_html = lawphil_main_html(response)
            text = clean_document_text(html_to_text(body_html))
            if len(text) > 500:
                title = self._title(response)
                slug = self._slug_from_url(url)
                yield LegalDocumentItem(
                    schema_version=1,
                    text=text,
                    title=title,
                    source_url=url,
                    source="lawphil",
                    doc_kind="jurisprudence",
                    citation_path=f"LawPhil Jurisprudence > {title}",
                    identifier=f"lawphil-juri-{slug}",
                    retrieved_at=None,
                    extra=None,
                )

        for href in response.css("a::attr(href)").getall():
            next_url = urldefrag(response.urljoin(href))[0]
            if next_url.lower().endswith(".pdf") or "/pdf/" in next_url.lower():
                continue
            if not self._is_judjuris_url(next_url):
                continue
            if next_url not in visited:
                yield response.follow(next_url, callback=self.parse)

    def _is_judjuris_url(self, url: str) -> bool:
        host = urlparse(url).netloc.lower().split(":")[0]
        if host not in self._lawphil_hosts:
            return False
        low = url.lower()
        if "/judjuris/" not in low:
            return False
        if not re.search(r"\.(html|htm)(\?.*)?$", low):
            return False
        return True

    def _title(self, response: Response) -> str:
        for sel in ("h1::text", "h2::text", "h3::text", "h4::text"):
            h = response.css(sel).get()
            if h:
                t = h.strip()
                if len(t) > 8 and "lawphil" not in t.lower():
                    return t[:500]
        t = response.css("title::text").get() or ""
        t = re.sub(r"\s+", " ", t).strip()
        t = re.sub(
            r"\s*-\s*The LawPhil Project\s*$",
            "",
            t,
            flags=re.IGNORECASE,
        ).strip()
        return t[:500] if t else response.url

    def _slug_from_url(self, url: str) -> str:
        slug = re.sub(r"^https?://[^/]+", "", url).strip("/")
        slug = re.sub(r"[^a-zA-Z0-9]+", "-", slug).strip("-").lower()
        return (slug or "doc")[:180]
