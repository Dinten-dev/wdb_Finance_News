from __future__ import annotations

from pathlib import Path
from typing import Any

from app.db.database import get_connection, init_db
from app.db.repository import insert_mentions, insert_sentiments, upsert_article
from app.enrich.normalizer import normalize_article
from app.enrich.ticker_extractor import extract_tickers
from app.ingest.api_ingest import APIIngestor
from app.ingest.rss_ingest import RSSIngestor
from app.ingest.scraper_ingest import ScraperIngestor
from app.nlp.sentiment import analyze_sentiments
from app.utils.logging_config import get_logger


def run_ingestion_pipeline(
    db_path: str | Path = "data/finance_news.db",
    fixtures_dir: str | Path = "tests/fixtures",
    force_offline: bool = True,
    api_url: str | None = None,
    rss_url: str | None = None,
    page_url: str | None = None,
) -> dict[str, Any]:
    logger = get_logger(__name__)
    fixtures = Path(fixtures_dir)

    api_fixture = fixtures / "api_sample.json"
    rss_fixture = fixtures / "rss_sample.xml"
    html_fixture = fixtures / "article_sample.html"

    sources: list[tuple[str, str, list[dict[str, Any]]]] = []

    api_ingestor = APIIngestor()
    rss_ingestor = RSSIngestor()
    scraper_ingestor = ScraperIngestor()

    try:
        sources.append(
            (
                "api_sample",
                "api",
                api_ingestor.fetch(
                    url=api_url,
                    fixture_path=api_fixture,
                    jsonpath_expr="$.articles[*]",
                    force_offline=force_offline,
                ),
            )
        )
    except Exception as exc:
        logger.exception("API ingestion failed: %s", exc)

    try:
        sources.append(
            (
                "rss_sample",
                "rss",
                rss_ingestor.fetch(
                    url=rss_url,
                    fixture_path=rss_fixture,
                    force_offline=force_offline,
                ),
            )
        )
    except Exception as exc:
        logger.exception("RSS ingestion failed: %s", exc)

    try:
        sources.append(
            (
                "scraper_sample",
                "scraper",
                scraper_ingestor.fetch(
                    url=page_url,
                    fixture_path=html_fixture,
                    force_offline=force_offline,
                ),
            )
        )
    except Exception as exc:
        logger.exception("Scraper ingestion failed: %s", exc)

    stats = {
        "sources": len(sources),
        "raw_articles": 0,
        "normalized_articles": 0,
        "inserted_articles": 0,
        "duplicates": 0,
        "mentions": 0,
        "sentiments": 0,
    }

    conn = get_connection(db_path)
    init_db(conn)

    for source_name, source_type, raw_items in sources:
        for raw in raw_items:
            stats["raw_articles"] += 1
            normalized = normalize_article(raw=raw, source=source_name, source_type=source_type)
            if normalized is None:
                continue
            stats["normalized_articles"] += 1

            article_id, inserted = upsert_article(conn, normalized)
            if not inserted:
                stats["duplicates"] += 1
                continue

            stats["inserted_articles"] += 1
            text_for_mentions = f"{normalized.title} {normalized.body}"
            mentions = extract_tickers(text_for_mentions)
            stats["mentions"] += insert_mentions(conn, article_id=article_id, mentions=mentions)

            sentiment_rows = []
            for mention in mentions:
                sentiment_rows.extend(analyze_sentiments(normalized.body, mention.ticker, enable_finbert=True))
            stats["sentiments"] += insert_sentiments(conn, article_id=article_id, sentiments=sentiment_rows)

    conn.close()
    return stats
