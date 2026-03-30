"""Item pipelines: timestamps, validation, dedupe, optional PDF text extraction."""

from __future__ import annotations

import hashlib
import io
import logging
import os
from datetime import datetime, timezone

from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem

logger = logging.getLogger(__name__)


class TimestampPipeline:
    """Set retrieved_at if missing."""

    def process_item(self, item, spider):  # noqa: ANN001
        adapter = ItemAdapter(item)
        if not adapter.get("retrieved_at"):
            adapter["retrieved_at"] = datetime.now(timezone.utc).isoformat()
        return item


class ValidationPipeline:
    """Drop items with no extractable text after PDF pipeline."""

    def process_item(self, item, spider):  # noqa: ANN001
        adapter = ItemAdapter(item)
        text = (adapter.get("text") or "").strip()
        if not text:
            raise DropItem(f"empty text: {adapter.get('source_url')}")
        return item


class DedupePipeline:
    """Optional dedupe by identifier or (source_url, citation_path).

    Uses an in-memory set of keys; for very large crawls with ``LAWSCRAPER_DEDUPE=1``,
    memory grows with the number of unique items (see project docs).
    """

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled
        self._seen: set[str] = set()

    @classmethod
    def from_crawler(cls, crawler):  # noqa: ANN001
        return cls(enabled=crawler.settings.getbool("DEDUPE_ENABLED", False))

    def process_item(self, item, spider):  # noqa: ANN001
        if not self.enabled:
            return item
        adapter = ItemAdapter(item)
        key = adapter.get("identifier") or ""
        if not key:
            url = adapter.get("source_url") or ""
            path = adapter.get("citation_path") or ""
            key = f"{url}::{path}"
        if not key or key == "::":
            blob = "|".join(
                [
                    adapter.get("source_url") or "",
                    adapter.get("citation_path") or "",
                    adapter.get("title") or "",
                    (adapter.get("text") or "")[:10_000],
                ]
            )
            digest = hashlib.md5(blob.encode("utf-8", errors="replace")).hexdigest()[:16]
            key = f"_h{digest}"
        if key in self._seen:
            raise DropItem(f"duplicate: {key}")
        self._seen.add(key)
        return item


class PdfTextPipeline:
    """Extract text from PDF on disk (``_pdf_path``) or legacy in-memory ``_pdf_bytes``."""

    def __init__(self, extract_enabled: bool) -> None:
        self.extract_enabled = extract_enabled

    @classmethod
    def from_crawler(cls, crawler):  # noqa: ANN001
        return cls(extract_enabled=crawler.settings.getbool("EXTRACT_PDF_TEXT", True))

    def process_item(self, item, spider):  # noqa: ANN001
        adapter = ItemAdapter(item)
        extra = dict(adapter.get("extra") or {})
        pdf_path = extra.pop("_pdf_path", None)
        pdf_bytes = extra.pop("_pdf_bytes", None)
        if pdf_path:
            try:
                with open(pdf_path, "rb") as pdf_file:
                    pdf_bytes = pdf_file.read()
            except OSError as exc:
                logger.warning("PDF read failed for %s: %s", adapter.get("source_url"), exc)
                pdf_bytes = None
            finally:
                try:
                    os.unlink(pdf_path)
                except OSError:
                    pass

        if pdf_bytes and self.extract_enabled:
            try:
                from pypdf import PdfReader

                reader = PdfReader(io.BytesIO(pdf_bytes))
                parts: list[str] = []
                for page in reader.pages:
                    t = page.extract_text() or ""
                    if t.strip():
                        parts.append(t.strip())
                adapter["text"] = "\n\n".join(parts).strip()
            except Exception as exc:  # noqa: BLE001
                logger.warning("PDF text extract failed for %s: %s", adapter.get("source_url"), exc)
                adapter["text"] = adapter.get("text") or ""
        elif pdf_bytes and not self.extract_enabled:
            adapter["text"] = adapter.get("text") or ""
        adapter["extra"] = extra or None
        return item
