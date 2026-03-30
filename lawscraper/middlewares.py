"""Downloader and spider middlewares."""

from __future__ import annotations

import os
from typing import Any

from scrapy import Spider
from scrapy.crawler import Crawler
from scrapy.http import Request, Response

from lawscraper.spiders.og_utils import is_official_gazette_url


class OfficialGazetteZyteBrowserMiddleware:
    """Route Official Gazette through Zyte API browser rendering when a key is set.

    The site sits behind Cloudflare and often returns 403 to datacenter IPs
    (including Zyte Scrapy Cloud) for plain HTTP downloads.
    """

    @classmethod
    def from_crawler(cls, crawler: Crawler) -> OfficialGazetteZyteBrowserMiddleware:
        # Scrapy Cloud merges preconfigured Zyte API key into settings; locally use env.
        key = (crawler.settings.get("ZYTE_API_KEY") or os.environ.get("ZYTE_API_KEY") or "").strip()
        enabled = crawler.settings.getbool("ZYTE_API_ENABLED", True)
        return cls(bool(key) and enabled)

    def __init__(self, active: bool) -> None:
        self._active = active

    def process_request(self, request: Request, spider: Spider) -> None:
        if not self._active:
            return None
        if not is_official_gazette_url(request.url or ""):
            return None
        if request.meta.get("zyte_api") is not None:
            return None
        if request.meta.get("zyte_api_automap") is False:
            return None
        request.meta["zyte_api"] = {"browserHtml": True}
        return None


class LawscraperSpiderMiddleware:
    """Placeholder for future per-spider hooks."""

    @classmethod
    def from_crawler(cls, crawler):  # noqa: ANN001
        return cls()

    def process_spider_input(self, response: Response, spider: Spider) -> None:
        return None

    def process_spider_output(self, response: Response, result: Any, spider: Spider):
        yield from result
