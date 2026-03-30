"""Tests for spider visit-state helper."""

from __future__ import annotations

from lawscraper.spiders.visit_state import visited_urls


class _BareSpider:
    """Minimal stand-in (no Scrapy ``state`` until visit_state adds it)."""


def test_visited_urls_creates_state_and_reuses_set():
    spider = _BareSpider()
    v = visited_urls(spider)
    assert isinstance(v, set)
    assert v is visited_urls(spider)
    v.add("https://example.com/a")
    assert "https://example.com/a" in visited_urls(spider)


def test_visited_urls_preserves_empty_state_dict_without_resetting():
    """Regression: empty ``state`` must not be treated as missing (``{}`` is falsy)."""
    spider = _BareSpider()
    spider.state = {}
    v = visited_urls(spider)
    v.add("https://lawphil.net/x")
    assert visited_urls(spider) is v
    assert "https://lawphil.net/x" in visited_urls(spider)


def test_visited_urls_reuses_existing__visited_from_state():
    spider = _BareSpider()
    existing: set[str] = {"https://seed.test/1"}
    spider.state = {"_visited": existing}
    assert visited_urls(spider) is existing
