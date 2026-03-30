"""Supreme Court E-Library: Republic Acts via DataTables API and showdocs HTML."""

from __future__ import annotations

import json
import re
from urllib.parse import urldefrag, urlparse

import scrapy
from scrapy.http import FormRequest, Request, Response, TextResponse

from lawscraper.items import LegalDocumentItem
from lawscraper.utils.html_extract import elibrary_showdocs_html
from lawscraper.utils.text import clean_document_text, html_to_text


class ScElibrarySpider(scrapy.Spider):
    name = "sc_elibrary"
    allowed_domains = ["elibrary.judiciary.gov.ph"]

    LIST_URL = "https://elibrary.judiciary.gov.ph/republic_acts"
    FETCH_URL = "https://elibrary.judiciary.gov.ph/republic_acts/fetch_ra"
    PAGE_LENGTH = 100

    custom_settings = {
        "DOWNLOAD_DELAY": 1.0,
        "AUTOTHROTTLE_TARGET_CONCURRENCY": 0.5,
        "CLOSESPIDER_ITEMCOUNT": 15_000,
    }

    _csrf_re = re.compile(r"csrf_test_name'\s*:\s*'([^']+)'")
    _showdocs_re = re.compile(
        r"href=['\"](https://elibrary\.judiciary\.gov\.ph/thebookshelf/showdocs/[^'\"]+)['\"]",
        re.IGNORECASE,
    )

    def start_requests(self):
        yield Request(self.LIST_URL, callback=self.parse_list_page, dont_filter=True)

    def parse_list_page(self, response: Response, **kwargs):
        if not isinstance(response, TextResponse):
            return
        m = self._csrf_re.search(response.text)
        if not m:
            self.logger.error("sc_elibrary: could not find csrf_test_name on %s", response.url)
            return
        csrf = m.group(1)
        yield self._fetch_ra_request(csrf, start=0, draw=1)

    def _fetch_ra_formdata(self, csrf: str, start: int, draw: int) -> list[tuple[str, str]]:
        length = self.PAGE_LENGTH
        orderable = ("false", "true", "false")
        pairs: list[tuple[str, str]] = [
            ("draw", str(draw)),
            ("start", str(start)),
            ("length", str(length)),
            ("csrf_test_name", csrf),
            ("search[value]", ""),
            ("search[regex]", "false"),
            ("order[0][column]", "1"),
            ("order[0][dir]", "asc"),
        ]
        for i in range(3):
            pairs += [
                (f"columns[{i}][data]", str(i)),
                (f"columns[{i}][name]", ""),
                (f"columns[{i}][searchable]", "true"),
                (f"columns[{i}][orderable]", orderable[i]),
                (f"columns[{i}][search][value]", ""),
                (f"columns[{i}][search][regex]", "false"),
            ]
        return pairs

    def _fetch_ra_request(self, csrf: str, start: int, draw: int) -> FormRequest:
        return FormRequest(
            url=self.FETCH_URL,
            formdata=self._fetch_ra_formdata(csrf, start, draw),
            callback=self.parse_fetch_ra,
            dont_filter=True,
            meta={"csrf": csrf, "start": start, "draw": draw},
            headers={
                "X-Requested-With": "XMLHttpRequest",
                "Referer": self.LIST_URL,
            },
        )

    def parse_fetch_ra(self, response: Response, **kwargs):
        if not isinstance(response, TextResponse):
            return
        csrf = response.meta["csrf"]
        start = response.meta["start"]
        draw = response.meta["draw"]
        try:
            payload = json.loads(response.text)
        except json.JSONDecodeError as exc:
            self.logger.error("sc_elibrary: invalid JSON from fetch_ra: %s", exc)
            return
        records_total = int(payload.get("recordsTotal") or 0)
        rows = payload.get("data") or []
        for row in rows:
            if not isinstance(row, (list, tuple)) or len(row) < 3:
                continue
            act_label = str(row[0]).strip()
            act_date = str(row[1]).strip()
            link_html = str(row[2])
            mm = self._showdocs_re.search(link_html)
            if not mm:
                continue
            doc_url = urldefrag(mm.group(1))[0]
            doc_id = urlparse(doc_url).path.rstrip("/").split("/")[-1] or "unknown"
            yield Request(
                doc_url,
                callback=self.parse_showdocs,
                meta={
                    "act_label": act_label,
                    "act_date": act_date,
                    "doc_id": doc_id,
                },
            )

        next_start = start + self.PAGE_LENGTH
        if next_start < records_total:
            yield self._fetch_ra_request(csrf, start=next_start, draw=draw + 1)

    def parse_showdocs(self, response: Response, **kwargs):
        if not isinstance(response, TextResponse):
            return
        doc_url = urldefrag(response.url)[0]
        body_html = elibrary_showdocs_html(response)
        text = clean_document_text(html_to_text(body_html))
        if len(text) < 400:
            return
        act_label = (response.meta.get("act_label") or "").strip()
        act_date = (response.meta.get("act_date") or "").strip()
        doc_id = (response.meta.get("doc_id") or "").strip() or "unknown"
        title = self._title(response, act_label)
        cite = act_label
        if act_date:
            cite = f"{act_label} ({act_date})" if act_label else act_date
        yield LegalDocumentItem(
            schema_version=1,
            text=text,
            title=title,
            source_url=doc_url,
            source="sc_elibrary",
            doc_kind="republic_act",
            citation_path=f"SC E-Library > {cite}",
            identifier=f"sc-elib-ra-{doc_id}",
            retrieved_at=None,
            extra=None,
        )

    def _title(self, response: Response, act_label: str) -> str:
        h = response.css("h2::text, h3::text").get()
        if h:
            t = re.sub(r"\s+", " ", h.strip())
            if len(t) > 5:
                return t[:500]
        if act_label:
            return act_label[:500]
        return response.url
