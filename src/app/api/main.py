from __future__ import annotations

from pathlib import Path
from typing import Any

from app.api.handlers import (
    export_sentiment_handler,
    get_articles_handler,
    get_sentiment_handler,
    get_tickers_handler,
)


class FallbackAPI:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = str(db_path)

    def get(self, path: str, **params: Any) -> dict[str, Any]:
        if path == "/articles":
            return get_articles_handler(self.db_path, **params)
        if path == "/tickers":
            return get_tickers_handler(self.db_path)
        if path.startswith("/sentiment/"):
            ticker = path.split("/", 2)[2]
            return get_sentiment_handler(self.db_path, ticker=ticker, **params)
        if path == "/export/sentiment":
            return export_sentiment_handler(self.db_path)
        return {"error": "not found"}


def create_app(db_path: str | Path = "data/finance_news.db") -> Any:
    try:
        from fastapi import FastAPI, Query

        app = FastAPI(title="Finance News API", version="0.1.0")

        @app.get("/articles")
        def get_articles(limit: int = Query(default=50, ge=1, le=500), offset: int = Query(default=0, ge=0)) -> dict:
            return get_articles_handler(db_path, limit=limit, offset=offset)

        @app.get("/tickers")
        def get_tickers() -> dict:
            return get_tickers_handler(db_path)

        @app.get("/sentiment/{ticker}")
        def get_sentiment(
            ticker: str,
            limit: int = Query(default=50, ge=1, le=500),
            offset: int = Query(default=0, ge=0),
        ) -> dict:
            return get_sentiment_handler(db_path, ticker=ticker, limit=limit, offset=offset)

        @app.get("/export/sentiment")
        def export_sentiment() -> dict:
            return export_sentiment_handler(db_path)

        return app
    except Exception:
        return FallbackAPI(db_path)
