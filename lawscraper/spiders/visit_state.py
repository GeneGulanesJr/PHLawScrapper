"""Lazy spider.state['_visited'] for JOBDIR persistence and plain crawls without JOBDIR."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from scrapy import Spider


def visited_urls(spider: Spider) -> set[str]:
    """Return the mutable visited-url set (created on ``spider.state`` if needed)."""
    if not hasattr(spider, "state"):
        spider.state = {}
    found = spider.state.get("_visited")
    if found is None:
        found = set()
        spider.state["_visited"] = found
    return found
