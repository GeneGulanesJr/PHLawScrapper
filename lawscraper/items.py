import scrapy


class LegalDocumentItem(scrapy.Item):
    """One logical document unit for downstream embedding (JSONL rows)."""

    schema_version = scrapy.Field()
    text = scrapy.Field()
    title = scrapy.Field()
    source_url = scrapy.Field()
    source = scrapy.Field()
    doc_kind = scrapy.Field()
    citation_path = scrapy.Field()
    identifier = scrapy.Field()
    retrieved_at = scrapy.Field()
    extra = scrapy.Field()
