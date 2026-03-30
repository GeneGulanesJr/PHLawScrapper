"""Ensure spiders are discoverable by Scrapy."""


def test_spider_modules_import():
    from lawscraper.spiders.chanrobles_codals import ChanRoblesCodalsSpider
    from lawscraper.spiders.lawphil_repacts import LawphilRepactsSpider
    from lawscraper.spiders.officialgazette_constitution import (
        OfficialGazetteConstitutionSpider,
    )
    from lawscraper.spiders.officialgazette_laws import OfficialGazetteLawsSpider
    from lawscraper.spiders.pdf_sources import PdfSourcesSpider

    assert OfficialGazetteConstitutionSpider.name == "officialgazette_constitution"
    assert OfficialGazetteLawsSpider.name == "officialgazette_laws"
    assert LawphilRepactsSpider.name == "lawphil_repacts"
    assert ChanRoblesCodalsSpider.name == "chanrobles_codals"
    assert PdfSourcesSpider.name == "pdf_sources"
