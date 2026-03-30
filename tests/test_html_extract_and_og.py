"""Main HTML extraction helpers (LawPhil, ChanRobles, Official Gazette-style pages)."""

from __future__ import annotations

from scrapy.http import HtmlResponse

from lawscraper.spiders import og_utils
from lawscraper.utils.html_extract import (
    chanrobles_main_html,
    elibrary_showdocs_html,
    lawphil_main_html,
)


def _response(url: str, body: bytes) -> HtmlResponse:
    return HtmlResponse(url=url, encoding="utf-8", body=body)


def test_og_extract_main_html_prefers_entry_content():
    filler = "w" * 220
    body = (
        f'<html><body><nav>short</nav><div class="entry-content"><p>{filler}</p>'
        f"<p>Act body</p></div></body></html>"
    ).encode()
    r = _response("https://www.officialgazette.gov.ph/laws/x/", body)
    frag = og_utils.extract_main_html_fragment(r)
    assert "entry-content" in frag
    assert "Act body" in frag
    assert "short" not in frag


def test_lawphil_main_html_prefers_div_content_when_large_enough():
    filler = "z" * 220
    body = (
        f'<html><body><div id="content"><section>{filler}<p>RA text</p></section></div>'
        f'<div class="footer">footer noise</div></body></html>'
    ).encode()
    r = _response("https://lawphil.net/statutes/repacts/ra1/ra_1_1.html", body)
    html = lawphil_main_html(r)
    assert "RA text" in html
    assert "footer noise" not in html


def test_lawphil_main_html_falls_back_to_body_when_blocks_are_short():
    body = b"<html><body><div id='content'>tiny</div><p>only body is long enough " + b"x" * 250 + b"</p></body></html>"
    r = _response("https://lawphil.net/statutes/repacts/", body)
    html = lawphil_main_html(r)
    assert len(html) > 100


def test_elibrary_showdocs_html_prefers_single_content():
    filler = "e" * 220
    body = (
        f"<html><body><nav>nav</nav><div class='single_content'><p>{filler}</p>"
        f"<p>RA full text</p></div></body></html>"
    ).encode()
    r = _response(
        "https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/2/123",
        body,
    )
    html = elibrary_showdocs_html(r)
    assert "RA full text" in html
    assert "nav" not in html


def test_chanrobles_main_html_prefers_td_text_then_body_fallback():
    filler = "c" * 220
    body = (
        f"<html><body><table><tr><td class='text'><p>{filler}</p><p>Code block</p></td></tr></table></body></html>"
    ).encode()
    r = _response("https://laws.chanrobles.com/civilcode/title1.htm", body)
    html = chanrobles_main_html(r)
    assert "Code block" in html

    short = b"<html><body><p>short</p><div>also short</div></body></html>"
    r2 = _response("https://chanrobles.com/deep/path/page.htm", short)
    html2 = chanrobles_main_html(r2)
    assert "short" in html2
