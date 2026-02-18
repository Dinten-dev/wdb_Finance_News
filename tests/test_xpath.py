from pathlib import Path

from app.ingest.scraper_ingest import ScraperIngestor


def test_xpath_parsing_from_offline_fixture() -> None:
    fixture = Path("tests/fixtures/article_sample.html")
    items = ScraperIngestor().fetch(
        url=None,
        fixture_path=fixture,
        force_offline=True,
    )
    assert len(items) == 1
    article = items[0]
    assert "NVDA" in article["title"]
    assert "NASDAQ:NVDA" in article["body"]
