"""Spider URL and parsing helpers."""

from __future__ import annotations

from scrapy.http import HtmlResponse

from lawscraper.spiders.chanrobles_codals import ChanRoblesCodalsSpider
from lawscraper.spiders.lawphil_repacts import LawphilRepactsSpider
from lawscraper.spiders.pdf_sources import PdfSourcesSpider


def test_pdf_sources_link_label_matches_href_without_xpath_injection():
    spider = PdfSourcesSpider()
    html = (
        b'<html><body>'
        b'<a href="doc.pdf">First PDF</a>'
        b'<a href="other.pdf">Second</a>'
        b"</body></html>"
    )
    response = HtmlResponse(url="https://sites.google.com/view/x", encoding="utf-8", body=html)
    assert spider._link_label(response, "doc.pdf") == "First PDF"
    assert spider._link_label(response, "missing.pdf") == ""


def test_lawphil_repacts_url_requires_allowlisted_host():
    spider = LawphilRepactsSpider()
    assert spider._is_repacts_url("https://lawphil.net/statutes/repacts/ra2000/ra_1_1.html") is True
    assert spider._is_repacts_url("https://www.lawphil.net/statutes/repacts/") is True
    assert spider._is_repacts_url("https://not-lawphil.net/statutes/repacts/") is False
    assert spider._is_repacts_url("https://evil.com/?ref=lawphil.net") is False


def test_chanrobles_follow_rejects_impostor_host():
    spider = ChanRoblesCodalsSpider()
    assert spider._follow_url("https://laws.chanrobles.com/foo.htm") is True
    assert spider._follow_url("https://evilchanrobles.com/page.htm") is False


def test_pdf_sources_title_from_url_percent_decoding():
    spider = PdfSourcesSpider()
    assert spider._title_from_url("https://x.example/a/b/Hello%20World%2Fv2.pdf") == "Hello World/v2"
