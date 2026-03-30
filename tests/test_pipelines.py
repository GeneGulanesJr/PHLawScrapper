"""Pipeline behavior (dedupe, PDF path handling)."""

from __future__ import annotations

import io
import os
import tempfile

import pytest
from itemadapter import ItemAdapter
from pypdf import PdfWriter
from scrapy.exceptions import DropItem

from lawscraper.pipelines import DedupePipeline, PdfTextPipeline


def _minimal_pdf_bytes() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def test_dedupe_empty_composite_uses_content_hash_not_shared_colon_key():
    pipe = DedupePipeline(enabled=True)
    item_a = {
        "identifier": "",
        "source_url": "",
        "citation_path": "",
        "title": "Doc A",
        "text": "alpha",
    }
    item_b = {
        "identifier": "",
        "source_url": "",
        "citation_path": "",
        "title": "Doc B",
        "text": "beta",
    }
    pipe.process_item(item_a, None)
    pipe.process_item(item_b, None)


def test_dedupe_duplicate_hash_dropped():
    pipe = DedupePipeline(enabled=True)
    item = {
        "identifier": "",
        "source_url": "",
        "citation_path": "",
        "title": "Same",
        "text": "identical",
    }
    pipe.process_item(item, None)
    with pytest.raises(DropItem):
        pipe.process_item(dict(item), None)


def test_pdf_text_pipeline_reads_path_and_unlinks():
    pdf_bytes = _minimal_pdf_bytes()
    fd, path = tempfile.mkstemp(suffix=".pdf")
    try:
        os.write(fd, pdf_bytes)
    finally:
        os.close(fd)

    pipe = PdfTextPipeline(extract_enabled=True)
    item = {
        "text": "",
        "source_url": "https://example.com/x.pdf",
        "extra": {"_pdf_path": path},
    }
    out = pipe.process_item(item, None)
    adapter = ItemAdapter(out)
    assert os.path.isfile(path) is False
    # Blank PDFs may yield no extractable text; pipeline must still run and clear extra.
    assert adapter.get("extra") in (None, {})


def test_dedupe_disabled_passes_duplicates():
    pipe = DedupePipeline(enabled=False)
    item = {"identifier": "x", "source_url": "u", "citation_path": "c"}
    pipe.process_item(item, None)
    pipe.process_item(dict(item), None)
