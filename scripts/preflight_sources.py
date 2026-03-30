#!/usr/bin/env python3
"""
Preflight: probe seed URLs for HTTP status, content hints, and robots.txt reachability.

Run locally and (recommended) from a Zyte Scrapy Cloud job environment before full crawls.
"""

from __future__ import annotations

import json
import ssl
import sys
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse


UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0.0.0 Safari/537.36 LawScrapper-Preflight/0.1"
)

SEEDS = [
    {
        "id": "official_gazette_constitution",
        "url": "https://www.officialgazette.gov.ph/constitutions/1987-constitution/",
    },
    {"id": "official_gazette_laws", "url": "https://www.officialgazette.gov.ph/laws/"},
    {"id": "lawphil_repacts", "url": "https://lawphil.net/statutes/repacts/"},
    {"id": "lawphil_consti", "url": "https://lawphil.net/consti/constitu.html"},
    {"id": "lawphil_judjuris", "url": "https://lawphil.net/judjuris/judjuris.html"},
    {
        "id": "sc_elibrary_republic_acts",
        "url": "https://elibrary.judiciary.gov.ph/republic_acts",
    },
    {"id": "chanrobles_otherlaws", "url": "https://chanrobles.com/otherlaws.htm"},
    {"id": "chanrobles_laws_ra", "url": "https://laws.chanrobles.com/republicacts"},
    {"id": "ecodal_downloads", "url": "https://sites.google.com/view/e-codal/home/downloads"},
    {
        "id": "pcw_constitution_pdf",
        "url": "https://pcw.gov.ph/assets/files/2020/03/philippine_constitution_1987.pdf",
    },
]


@dataclass
class ProbeResult:
    id: str
    url: str
    status_category: str
    final_url: str
    content_type: str
    content_class: str
    robots_txt: str
    error: str | None
    checked_at: str


def _status_category(code: int) -> str:
    if 200 <= code < 300:
        return "2xx"
    if 300 <= code < 400:
        return "3xx"
    if 400 <= code < 500:
        return "4xx"
    if 500 <= code < 600:
        return "5xx"
    return "unknown"


def _classify_body(content_type: str, snippet: bytes) -> str:
    ct = (content_type or "").lower()
    if "pdf" in ct or snippet.startswith(b"%PDF"):
        return "pdf"
    if "html" in ct or snippet.lstrip().startswith(b"<"):
        return "html"
    if not snippet:
        return "empty"
    return "binary"


def _probe_robots(url: str) -> str:
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        return "invalid"
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    req = urllib.request.Request(robots_url, headers={"User-Agent": UA}, method="GET")
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=25, context=ctx) as resp:
            code = getattr(resp, "status", resp.getcode())
            if 200 <= int(code) < 300:
                return "ok"
            if int(code) == 404:
                return "missing"
            return f"http_{code}"
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return "missing"
        if exc.code in (401, 403):
            return "blocked"
        return f"http_{exc.code}"
    except Exception:
        return "error"


def _head_or_get(url: str) -> tuple[str, str, str, bytes, str | None]:
    """Return status_category, final_url, content_type, snippet, error."""
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
            final = getattr(resp, "geturl", lambda: url)()
            code = getattr(resp, "status", resp.getcode())
            ctype = resp.headers.get("Content-Type", "")
            body = resp.read(65536)
            return _status_category(int(code)), final, ctype, body, None
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read(65536)
        except Exception:
            body = b""
        return (
            _status_category(exc.code),
            getattr(exc, "url", url) or url,
            exc.headers.get("Content-Type", "") if exc.headers else "",
            body,
            None,
        )
    except Exception as exc:  # noqa: BLE001
        return "error", url, "", b"", str(exc)


def main() -> int:
    out: list[dict[str, Any]] = []
    for seed in SEEDS:
        sid = seed["id"]
        url = seed["url"]
        robots = _probe_robots(url)
        cat, final, ctype, snippet, err = _head_or_get(url)
        klass = _classify_body(ctype, snippet)
        if cat == "error":
            content_class = "error"
        elif cat.startswith("4") and klass == "html":
            content_class = "blocked"
        else:
            content_class = klass
        result = ProbeResult(
            id=sid,
            url=url,
            status_category=cat,
            final_url=final,
            content_type=ctype,
            content_class=content_class,
            robots_txt=robots,
            error=err,
            checked_at=datetime.now(timezone.utc).isoformat(),
        )
        out.append(asdict(result))

    print(json.dumps(out, indent=2, ensure_ascii=False))
    bad = [r for r in out if r["status_category"] not in ("2xx", "3xx")]
    if bad:
        print(
            "\nPreflight: non-success HTTP for some seeds "
            f"({len(bad)}). Review before full crawl.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
