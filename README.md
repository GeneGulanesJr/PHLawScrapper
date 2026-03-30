# LawScrapper

Scrapy project that collects Philippine legal text from public sources and writes **JSONL** exports (embedding-friendly: `text`, metadata, `schema_version`).

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run spiders

JSONL files are written under `exports/` (gitignored).

```bash
python -m scrapy crawl officialgazette_constitution
python -m scrapy crawl officialgazette_laws
python -m scrapy crawl lawphil_repacts
python -m scrapy crawl chanrobles_codals
python -m scrapy crawl pdf_sources
```

### Optional environment

- `LAWSCRAPER_DEDUPE=1` — drop duplicate items by `identifier` (or URL + citation) within a run.
- `LAWSCRAPER_EXTRACT_PDF_TEXT=0` — skip `pypdf` extraction for PDF items (items with empty text are dropped).
- `LAWSCRAPER_LOG_LEVEL=DEBUG`

## Preflight (recommended)

Probe seed URLs from **your** network (and again from Zyte after deploy):

```bash
python scripts/preflight_sources.py
```

Exit code `2` means at least one seed did not return `2xx/3xx` — review before large crawls.

## Zyte Scrapy Cloud

1. Create a Scrapy Cloud project and note its numeric **project id**.
2. Edit `scrapinghub.yml` — set `project:` to that id (and adjust `stack:` to the stack Zyte recommends for your account).
3. Install CLI: `pip install shub`
4. `shub login` (API key from Zyte dashboard — do not commit it)
5. From this repo root: `shub deploy <PROJECT_ID>`
6. Start jobs from the Zyte UI or `shub schedule` / documented CLI for your stack.

## Output schema (JSONL)

Each line is one item with at least:

- `schema_version` (int, currently `1`)
- `text` (plain text)
- `title`, `source_url`, `source`, `doc_kind`, `citation_path`, `identifier`
- `retrieved_at` (ISO-8601 UTC)

## Legal / polite use

Respect site terms and robots rules. Defaults use `ROBOTSTXT_OBEY = True`, autothrottle, and conservative concurrency.

## Tests

```bash
python -m pytest
```
