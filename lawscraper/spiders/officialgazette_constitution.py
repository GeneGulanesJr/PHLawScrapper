"""1987 Constitution pages on Official Gazette (HTML)."""

from __future__ import annotations

import re
from urllib.parse import urldefrag

import scrapy
from scrapy.http import Response, TextResponse

from lawscraper.items import LegalDocumentItem
from lawscraper.spiders import og_utils
from lawscraper.spiders.visit_state import visited_urls


class OfficialGazetteConstitutionSpider(scrapy.Spider):
    name = "officialgazette_constitution"
    allowed_domains = ["officialgazette.gov.ph"]
    start_urls = [
        "https://www.officialgazette.gov.ph/constitutions/1987-constitution/",
    ]

    custom_settings = {
        **og_utils.OFFICIAL_GAZETTE_CLIENT_SETTINGS,
        "DOWNLOAD_DELAY": 1.5,
        "AUTOTHROTTLE_TARGET_CONCURRENCY": 0.5,
        "CLOSESPIDER_ITEMCOUNT": 2000,
        "DEPTH_LIMIT": 6,
    }

    def parse(self, response: Response, **kwargs):
        if not isinstance(response, TextResponse):
            return
        url = urldefrag(response.url)[0]
        visited = visited_urls(self)
        if url in visited:
            return
        visited.add(url)

        text = og_utils.page_text(response)
        if len(text) > 300:
            path = self._citation_path(response)
            yield LegalDocumentItem(
                schema_version=1,
                text=text,
                title=og_utils.extract_title(response),
                source_url=url,
                source="official_gazette",
                doc_kind="constitution",
                citation_path=path,
                identifier=self._identifier(url, path),
                retrieved_at=None,
                extra=None,
            )

        for href in response.css("a::attr(href)").getall():
            next_url = urldefrag(response.urljoin(href))[0]
            if (
                next_url not in visited
                and og_utils.constitution_follow_url(next_url)
            ):
                yield response.follow(next_url, callback=self.parse)

    def _citation_path(self, response: Response) -> str:
        title = og_utils.extract_title(response)
        return f"1987 Constitution > {title}"

    def _identifier(self, url: str, citation_path: str) -> str:
        slug = re.sub(r"^https?://[^/]+", "", url).strip("/").replace("/", "_")
        if not slug:
            slug = "root"
        return f"og-const-1987-{slug}"

