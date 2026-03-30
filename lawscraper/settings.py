"""Scrapy settings for LawScraper."""

import os

from lawscraper.paths import exports_dir

# Local: set ZYTE_API_KEY in the environment to use Zyte API (e.g. browserHtml for OG).
# Scrapy Cloud: Zyte API credentials are preconfigured per job; every job has SHUB_JOBKEY,
# so we enable scrapy-zyte-api handlers on cloud even when this env var is empty here.
ZYTE_API_KEY = os.environ.get("ZYTE_API_KEY", "").strip()
_SCRAPY_CLOUD_JOB = bool(os.environ.get("SHUB_JOBKEY"))
_USE_ZYTE_API_HANDLERS = bool(ZYTE_API_KEY) or _SCRAPY_CLOUD_JOB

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

if _USE_ZYTE_API_HANDLERS:
    ZYTE_API_FALLBACK_HTTP_HANDLER = (
        "scrapy.core.downloader.handlers.http.HTTPDownloadHandler"
    )
    ZYTE_API_FALLBACK_HTTPS_HANDLER = (
        "scrapy.core.downloader.handlers.http.HTTPDownloadHandler"
    )
    DOWNLOAD_HANDLERS = {
        "http": "scrapy_zyte_api.handler.ScrapyZyteAPIHTTPDownloadHandler",
        "https": "scrapy_zyte_api.handler.ScrapyZyteAPIHTTPSDownloadHandler",
    }
    DOWNLOADER_MIDDLEWARES = {
        "lawscraper.middlewares.OfficialGazetteZyteBrowserMiddleware": 549,
        "scrapy_zyte_api.ScrapyZyteAPIDownloaderMiddleware": 633,
    }
    SPIDER_MIDDLEWARES = {
        "scrapy_zyte_api.ScrapyZyteAPISpiderMiddleware": 100,
        **SPIDER_MIDDLEWARES,
        "scrapy_zyte_api.ScrapyZyteAPIRefererSpiderMiddleware": 1000,
    }
    REQUEST_FINGERPRINTER_CLASS = (
        "scrapy_zyte_api.ScrapyZyteAPIRequestFingerprinter"
    )
    ZYTE_API_TRANSPARENT_MODE = False

ITEM_PIPELINES = {
    "lawscraper.pipelines.TimestampPipeline": 100,
    "lawscraper.pipelines.PdfTextPipeline": 150,
    "lawscraper.pipelines.ValidationPipeline": 200,
    "lawscraper.pipelines.DedupePipeline": 300,
}

DEDUPE_ENABLED = os.environ.get("LAWSCRAPER_DEDUPE", "0") == "1"
EXTRACT_PDF_TEXT = os.environ.get("LAWSCRAPER_EXTRACT_PDF_TEXT", "1") == "1"

LOG_LEVEL = os.environ.get("LAWSCRAPER_LOG_LEVEL", "INFO")
