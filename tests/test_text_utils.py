"""Tests for text utilities."""

from lawscraper.utils.text import (
    clean_document_text,
    html_to_text,
    normalize_whitespace,
    remove_garbled_unicode,
)


def test_normalize_whitespace_collapses_spaces():
    assert normalize_whitespace("a   b\n\n\nc") == "a b\n\nc"


def test_html_to_text_strips_tags():
    raw = "<div><p>Hello <b>world</b></p><script>x</script></div>"
    out = html_to_text(raw)
    assert "Hello" in out and "world" in out
    assert "script" not in out.lower()


def test_clean_document_text():
    assert clean_document_text("  line1  \n\n  line2  ") == "line1\nline2"


def test_remove_garbled_unicode_strips_exotic_symbols():
    noisy = "Hello ℒαwρhi World"
    out = remove_garbled_unicode(noisy)
    assert "Hello" in out and "World" in out
    assert "ℒ" not in out
