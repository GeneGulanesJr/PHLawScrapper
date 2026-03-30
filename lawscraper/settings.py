"""Scrapy settings for LawScraper."""

import os

from lawscraper.paths import exports_dir

BOT_NAME = "lawscraper"
SPIDER_MODULES = ["lawscraper.spiders"]
NEWSPIDER_MODULE = "lawscraper.spiders"

ROBOTSTXT_OBEY = True

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0.0.0 Safari/537.36 LawScrapper/0.1 (+https://github.com/)"
)

DEFAULT_REQUEST_HEADERS = {
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,"
        "image/avif,image/webp,*/*;q=0.8"
    ),
    "Accept-Language": "en-US,en;q=0.9,fil;q=0.8",
}

CONCURRENT_REQUESTS = 8
DOWNLOAD_DELAY = 1.0
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1.0
AUTOTHROTTLE_MAX_DELAY = 30.0
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0

RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

TELNETCONSOLE_ENABLED = False

TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"

FEEDS = {
    str(exports_dir() / "%(name)s_%(time)s.jsonl"): {
        "format": "jsonlines",
        "encoding": "utf8",
        "overwrite": False,
        "fields": None,
        "item_export_kwargs": {"ensure_ascii": False},
    },
}

EXTENSIONS = {
    "lawscraper.extensions.EnsureExportsExtension": 0,
}

SPIDER_MIDDLEWARES = {
    "lawscraper.middlewares.LawscraperSpiderMiddleware": 543,
}

ITEM_PIPELINES = {
    "lawscraper.pipelines.TimestampPipeline": 100,
    "lawscraper.pipelines.PdfTextPipeline": 150,
    "lawscraper.pipelines.ValidationPipeline": 200,
    "lawscraper.pipelines.DedupePipeline": 300,
}

DEDUPE_ENABLED = os.environ.get("LAWSCRAPER_DEDUPE", "0") == "1"
EXTRACT_PDF_TEXT = os.environ.get("LAWSCRAPER_EXTRACT_PDF_TEXT", "1") == "1"

LOG_LEVEL = os.environ.get("LAWSCRAPER_LOG_LEVEL", "INFO")
