from pathlib import Path
import tempfile

from app.api.handlers import (
    export_sentiment_handler,
    get_articles_handler,
    get_sentiment_handler,
    get_tickers_handler,
)
from app.services.pipeline import run_ingestion_pipeline


def test_api_handlers_return_expected_payloads() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "finance.db"
        export_path = Path(tmp) / "sentiment.csv"

        stats = run_ingestion_pipeline(
            db_path=db_path,
            fixtures_dir="tests/fixtures",
            force_offline=True,
        )
        assert stats["inserted_articles"] >= 3

        articles = get_articles_handler(db_path, limit=10, offset=0)
        assert len(articles["items"]) >= 3

        tickers = get_tickers_handler(db_path)
        symbols = {item["ticker"] for item in tickers["items"]}
        assert "TSLA" in symbols

        sentiment = get_sentiment_handler(db_path, ticker="TSLA", limit=10, offset=0)
        assert sentiment["ticker"] == "TSLA"
        assert len(sentiment["items"]) >= 1

        exported = export_sentiment_handler(db_path, output_path=export_path)
        assert exported["status"] == "ok"
        assert export_path.exists()
