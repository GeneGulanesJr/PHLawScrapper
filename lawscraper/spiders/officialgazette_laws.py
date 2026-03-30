"""Official Gazette laws / issuances (HTML)."""

from __future__ import annotations

import re
from urllib.parse import urldefrag

import scrapy
from scrapy.http import Response, TextResponse

from lawscraper.items import LegalDocumentItem
from lawscraper.spiders import og_utils
from lawscraper.spiders.visit_state import visited_urls


class OfficialGazetteLawsSpider(scrapy.Spider):
    name = "officialgazette_laws"
    allowed_domains = ["officialgazette.gov.ph"]
    start_urls = ["https://www.officialgazette.gov.ph/laws/"]

    custom_settings = {
        **og_utils.OFFICIAL_GAZETTE_CLIENT_SETTINGS,
        "DOWNLOAD_DELAY": 1.5,
        "AUTOTHROTTLE_TARGET_CONCURRENCY": 0.5,
        "CLOSESPIDER_ITEMCOUNT": 5000,
        "DEPTH_LIMIT": 8,
    }

    def parse(self, response: Response, **kwargs):
        if not isinstance(response, TextResponse):
            return
        url = urldefrag(response.url)[0]
        visited = visited_urls(self)
        if url in visited:
            return
        visited.add(url)

        if og_utils.looks_like_law_detail(url):
            text = og_utils.page_text(response)
            if len(text) > 400:
                title = og_utils.extract_title(response)
                yield LegalDocumentItem(
                    schema_version=1,
                    text=text,
                    title=title,
                    source_url=url,
                    source="official_gazette",
                    doc_kind="law",
                    citation_path=f"Official Gazette > Laws > {title}",
                    identifier=self._identifier(url),
                    retrieved_at=None,
                    extra=None,
                )

        for href in response.css("a::attr(href)").getall():
            next_url = urldefrag(response.urljoin(href))[0]
            if next_url in visited:
                continue
            if og_utils.law_discovery_url(next_url):
                yield response.follow(next_url, callback=self.parse)

    def _identifier(self, url: str) -> str:
        slug = re.sub(r"^https?://[^/]+", "", url).strip("/").replace("/", "_")
        return f"og-law-{slug}"

