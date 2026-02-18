from __future__ import annotations

from pathlib import Path
from typing import Any

from app.db.database import get_connection, init_db
from app.db.repository import list_articles, list_tickers, sentiment_for_ticker
from app.services.exporter import export_sentiment_timeseries


def _clamp_pagination(limit: int, offset: int) -> tuple[int, int]:
    limit = max(1, min(int(limit), 500))
    offset = max(0, int(offset))
    return limit, offset


def get_articles_handler(db_path: str | Path, limit: int = 50, offset: int = 0) -> dict[str, Any]:
    limit, offset = _clamp_pagination(limit, offset)
    conn = get_connection(db_path)
    init_db(conn)
    rows = list_articles(conn, limit=limit, offset=offset)
    conn.close()
    return {"limit": limit, "offset": offset, "items": rows}


def get_tickers_handler(db_path: str | Path) -> dict[str, Any]:
    conn = get_connection(db_path)
    init_db(conn)
    rows = list_tickers(conn)
    conn.close()
    return {"items": rows}


def get_sentiment_handler(
    db_path: str | Path,
    ticker: str,
    limit: int = 50,
    offset: int = 0,
) -> dict[str, Any]:
    limit, offset = _clamp_pagination(limit, offset)
    conn = get_connection(db_path)
    init_db(conn)
    rows = sentiment_for_ticker(conn, ticker=ticker, limit=limit, offset=offset)
    conn.close()
    return {"ticker": ticker.upper(), "limit": limit, "offset": offset, "items": rows}


def export_sentiment_handler(
    db_path: str | Path,
    output_path: str | Path = "exports/sentiment_timeseries.csv",
) -> dict[str, Any]:
    output = export_sentiment_timeseries(db_path=db_path, output_path=output_path)
    return {"path": str(output), "status": "ok"}
