"""HTML/plain text normalization for embedding-friendly output."""

from __future__ import annotations

import re
from html import unescape

from w3lib.html import remove_tags


def strip_boilerplate_lines(text: str) -> str:
    """Remove common nav/footer noise lines (heuristic)."""
    skip_prefixes = (
        "skip to content",
        "menu",
        "search",
        "cookie",
        "privacy policy",
        "share on",
    )
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        low = stripped.lower()
        if not stripped:
            continue
        if any(low.startswith(p) for p in skip_prefixes) and len(stripped) < 120:
            continue
        lines.append(stripped)
    return "\n".join(lines)


def normalize_whitespace(text: str) -> str:
    """Collapse excessive whitespace; preserve paragraph breaks."""
    text = unescape(text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def html_to_text(html_fragment: str) -> str:
    """Convert HTML fragment to plain text (lightweight)."""
    if not html_fragment:
        return ""
    text = remove_tags(html_fragment, which_ones=("script", "style", "noscript"))
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = remove_tags(text)
    return normalize_whitespace(text)


def remove_garbled_unicode(text: str) -> str:
    """Drop likely OCR/encoding noise while keeping Latin extended and common punctuation."""
    return re.sub(
        r"[^\x00-\x7F\u00C0-\u024F\u2013-\u2027\u2030-\u205E]+",
        "",
        text,
    )


def clean_document_text(raw: str) -> str:
    """Full pipeline: boilerplate heuristic + whitespace + light garbled-unicode strip."""
    return normalize_whitespace(
        strip_boilerplate_lines(remove_garbled_unicode(raw)),
    )
