"""Best-effort main-content HTML extraction for non-OG sites."""

from __future__ import annotations

from scrapy.http import Response


def lawphil_main_html(response: Response) -> str:
    selectors = (
        "div#content",
        "table[width='100%']",
        "article",
        "main",
        "div.content",
    )
    for sel in selectors:
        frag = response.css(sel).get()
        if frag and len(frag) > 200:
            return frag
    return response.css("body").get() or ""


def elibrary_showdocs_html(response: Response) -> str:
    selectors = (
        "div.single_content",
        "div#single_content",
        "article",
        "main",
        "div.content",
    )
    for sel in selectors:
        frag = response.css(sel).get()
        if frag and len(frag) > 200:
            return frag
    return response.css("body").get() or ""


def chanrobles_main_html(response: Response) -> str:
    selectors = (
        "td.text",
        "div#content",
        "article",
        "main",
        "div.content",
    )
    for sel in selectors:
        frag = response.css(sel).get()
        if frag and len(frag) > 200:
            return frag
    return response.css("body").get() or ""
