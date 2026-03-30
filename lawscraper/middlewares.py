"""Downloader and spider middlewares."""

from __future__ import annotations

from typing import Any

from scrapy import Spider
from scrapy.http import Response


class LawscraperSpiderMiddleware:
    """Placeholder for future per-spider hooks."""

    @classmethod
    def from_crawler(cls, crawler):  # noqa: ANN001
        return cls()

    def process_spider_input(self, response: Response, spider: Spider) -> None:
        return None

    def process_spider_output(self, response: Response, result: Any, spider: Spider):
        yield from result
