"""Scrapy extensions (engine hooks)."""

from __future__ import annotations

from scrapy import signals
from scrapy.crawler import Crawler


class EnsureExportsExtension:
    """Create exports directory when the engine starts (avoids settings import mkdir)."""

    @classmethod
    def from_crawler(cls, crawler: Crawler) -> EnsureExportsExtension:
        ext = cls()
        crawler.signals.connect(ext._on_engine_started, signal=signals.engine_started)
        return ext

    def _on_engine_started(self) -> None:
        from lawscraper.paths import ensure_exports_dir, ensure_pdf_staging_dir

        ensure_exports_dir()
        ensure_pdf_staging_dir()
