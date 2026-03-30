"""Filesystem paths shared by settings and extensions (no import-time side effects)."""

from __future__ import annotations

from pathlib import Path

_EXPORTS_DIR = Path(__file__).resolve().parent.parent / "exports"


def exports_dir() -> Path:
    return _EXPORTS_DIR


def ensure_exports_dir() -> Path:
    _EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    return _EXPORTS_DIR


def pdf_staging_dir() -> Path:
    """Project-local PDF staging (similar role to Scrapy ``FILES_STORE`` for our response.body flow)."""
    return _EXPORTS_DIR / ".pdf_staging"


def ensure_pdf_staging_dir() -> Path:
    ensure_exports_dir()
    d = pdf_staging_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d
