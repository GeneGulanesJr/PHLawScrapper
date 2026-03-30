"""Ensure spiders are discoverable by Scrapy."""


def test_spider_modules_import():
    from lawscraper.spiders.chanrobles_codals import ChanRoblesCodalsSpider
    from lawscraper.spiders.lawphil_consti import LawphilConstiSpider
    from lawscraper.spiders.lawphil_judjuris import LawphilJudjurisSpider
    from lawscraper.spiders.lawphil_repacts import LawphilRepactsSpider
    from lawscraper.spiders.officialgazette_constitution import (
        OfficialGazetteConstitutionSpider,
    )
    from lawscraper.spiders.officialgazette_laws import OfficialGazetteLawsSpider
    from lawscraper.spiders.pdf_sources import PdfSourcesSpider
    from lawscraper.spiders.sc_elibrary import ScElibrarySpider

    assert OfficialGazetteConstitutionSpider.name == "officialgazette_constitution"
    assert OfficialGazetteLawsSpider.name == "officialgazette_laws"
    assert LawphilRepactsSpider.name == "lawphil_repacts"
    assert LawphilConstiSpider.name == "lawphil_consti"
    assert LawphilJudjurisSpider.name == "lawphil_judjuris"
    assert ScElibrarySpider.name == "sc_elibrary"
    assert ChanRoblesCodalsSpider.name == "chanrobles_codals"
    assert PdfSourcesSpider.name == "pdf_sources"
