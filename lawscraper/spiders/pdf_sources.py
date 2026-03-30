"""PCW constitution PDF and eCodal Google Sites PDF discovery."""

from __future__ import annotations

import hashlib
import re
from urllib.parse import urldefrag, unquote

import scrapy
from scrapy import signals
from scrapy.http import Response, TextResponse

from lawscraper.items import LegalDocumentItem
from lawscraper.paths import ensure_pdf_staging_dir


PCW_CONSTITUTION_PDF = (
    "https://pcw.gov.ph/assets/files/2020/03/philippine_constitution_1987.pdf"
)
ECODAL_DOWNLOADS = "https://sites.google.com/view/e-codal/home/downloads"


class PdfSourcesSpider(scrapy.Spider):
    name = "pdf_sources"
    allowed_domains = [
        "pcw.gov.ph",
        "sites.google.com",
        "drive.google.com",
        "docs.google.com",
    ]

    custom_settings = {
        "DOWNLOAD_DELAY": 1.5,
        "CONCURRENT_REQUESTS": 4,
        "CLOSESPIDER_ITEMCOUNT": 500,
        "DEPTH_LIMIT": 4,
    }

    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        spider = super().from_crawler(crawler, *args, **kwargs)
        crawler.signals.connect(spider._cleanup_pdf_staging, signal=signals.spider_closed)
        return spider

    def _cleanup_pdf_staging(self, spider, reason):
        """Remove leftover staging files after a run (crash orphans survive until a later successful close)."""
        _ = reason
        if spider is not self:
            return
        from lawscraper.paths import pdf_staging_dir

        d = pdf_staging_dir()
        if not d.is_dir():
            return
        for p in d.glob("*.pdf"):
            try:
                p.unlink()
            except OSError:
                pass

    def start_requests(self):
        yield scrapy.Request(
            PCW_CONSTITUTION_PDF,
            callback=self.parse_pdf,
            dont_filter=True,
            meta={
                "title": "1987 Constitution (PCW PDF)",
                "source": "pcw",
                "doc_kind": "constitution_pdf",
                "citation_path": "1987 Constitution > PCW PDF",
                "identifier": "pcw-constitution-1987-pdf",
            },
        )
        yield scrapy.Request(
            ECODAL_DOWNLOADS,
            callback=self.parse_ecodal,
        )

    def parse_pdf(self, response: Response):
        meta = response.meta
        url = urldefrag(response.url)[0]
        staging = ensure_pdf_staging_dir()
        digest = hashlib.sha256(url.encode("utf-8", errors="replace")).hexdigest()
        path = staging / f"{digest}.pdf"
        path.write_bytes(response.body)
        yield LegalDocumentItem(
            schema_version=1,
            text="",
            title=meta.get("title") or url,
            source_url=url,
            source=meta.get("source") or "pdf",
            doc_kind=meta.get("doc_kind") or "pdf",
            citation_path=meta.get("citation_path") or url,
            identifier=meta.get("identifier") or self._slug_id(url),
            retrieved_at=None,
            extra={
                "_pdf_path": str(path),
            },
        )

    def parse_ecodal(self, response: Response):
        if not isinstance(response, TextResponse):
            return
        for href in response.css("a::attr(href)").getall():
            u = urldefrag(response.urljoin(href))[0]
            low = u.lower()
            if low.endswith(".pdf"):
                title = self._link_label(response, href) or u
                yield scrapy.Request(
                    u,
                    callback=self.parse_pdf,
                    meta={
                        "title": title,
                        "source": "ecodal",
                        "doc_kind": "code_pdf",
                        "citation_path": f"eCodal > {title}",
                        "identifier": self._slug_id(u),
                    },
                )
            elif "drive.google.com" in low and "/file/d/" in low:
                yield scrapy.Request(
                    u,
                    callback=self.parse_ecodal_drive_page,
                    meta={"referrer": response.url},
                )

    def parse_ecodal_drive_page(self, response: Response):
        """Best-effort: follow Google Drive PDF links from file preview pages."""
        if not isinstance(response, TextResponse):
            return
        for href in response.css('a[href*=".pdf"]::attr(href)').getall():
            u = response.urljoin(href)
            if u.lower().endswith(".pdf"):
                yield scrapy.Request(
                    u,
                    callback=self.parse_pdf,
                    meta={
                        "title": self._title_from_url(u),
                        "source": "ecodal",
                        "doc_kind": "code_pdf",
                        "citation_path": f"eCodal > {self._title_from_url(u)}",
                        "identifier": self._slug_id(u),
                    },
                )

    def _link_label(self, response: Response, href: str) -> str:
        for anchor in response.css("a"):
            if anchor.attrib.get("href") == href:
                raw = anchor.css("::text").get()
                if raw:
                    return re.sub(r"\s+", " ", raw).strip()
        return ""

    def _title_from_url(self, url: str) -> str:
        m = re.search(r"([^/]+)\.pdf$", url, re.I)
        return unquote(m.group(1)) if m else url

    def _slug_id(self, url: str) -> str:
        slug = re.sub(r"^https?://[^/]+", "", url).strip("/")
        slug = re.sub(r"[^a-zA-Z0-9]+", "-", slug).strip("-").lower()
        return f"pdf-{slug[:160]}"
