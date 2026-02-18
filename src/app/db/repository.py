from __future__ import annotations

import sqlite3
from typing import Any

from app.models.entities import ArticleNormalized, SentimentResult, TickerMention
from app.utils.timeparse import utc_now_iso


def upsert_article(conn: sqlite3.Connection, article: ArticleNormalized) -> tuple[int, bool]:
    row = conn.execute(
        "SELECT id FROM articles WHERE url_hash = ?",
        (article.url_hash,),
    ).fetchone()
    if row:
        return int(row["id"]), False

    cursor = conn.execute(
        """
        INSERT INTO articles (
            source, source_type, url, url_hash, title, body, published_at, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            article.source,
            article.source_type,
            article.url,
            article.url_hash,
            article.title,
            article.body,
            article.published_at,
            utc_now_iso(),
        ),
    )
    conn.commit()
    return int(cursor.lastrowid), True


def insert_mentions(conn: sqlite3.Connection, article_id: int, mentions: list[TickerMention]) -> int:
    inserted = 0
    for mention in mentions:
        exists = conn.execute(
            "SELECT 1 FROM mentions WHERE article_id = ? AND ticker = ? AND method = ?",
            (article_id, mention.ticker, mention.method),
        ).fetchone()
        if exists:
            continue
        conn.execute(
            "INSERT INTO mentions (article_id, ticker, confidence, method) VALUES (?, ?, ?, ?)",
            (article_id, mention.ticker, mention.confidence, mention.method),
        )
        inserted += 1
    conn.commit()
    return inserted


def insert_sentiments(
    conn: sqlite3.Connection,
    article_id: int,
    sentiments: list[SentimentResult],
) -> int:
    inserted = 0
    for item in sentiments:
        exists = conn.execute(
            "SELECT 1 FROM sentiments WHERE article_id = ? AND ticker = ? AND model = ?",
            (article_id, item.ticker, item.model),
        ).fetchone()
        if exists:
            continue
        conn.execute(
            """
            INSERT INTO sentiments (article_id, ticker, model, score, label, confidence, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                article_id,
                item.ticker,
                item.model,
                item.score,
                item.label,
                item.confidence,
                utc_now_iso(),
            ),
        )
        inserted += 1
    conn.commit()
    return inserted


def list_articles(conn: sqlite3.Connection, limit: int = 50, offset: int = 0) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT id, source, source_type, url, url_hash, title, body, published_at, created_at
        FROM articles
        ORDER BY COALESCE(published_at, created_at) DESC
        LIMIT ? OFFSET ?
        """,
        (limit, offset),
    ).fetchall()
    return [dict(r) for r in rows]


def list_tickers(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT ticker, COUNT(*) AS mentions
        FROM mentions
        GROUP BY ticker
        ORDER BY mentions DESC, ticker ASC
        """
    ).fetchall()
    return [dict(r) for r in rows]


def sentiment_for_ticker(
    conn: sqlite3.Connection,
    ticker: str,
    limit: int = 50,
    offset: int = 0,
) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT s.id, s.article_id, s.ticker, s.model, s.score, s.label, s.confidence, s.created_at,
               a.title, a.url, a.published_at
        FROM sentiments s
        JOIN articles a ON a.id = s.article_id
        WHERE s.ticker = ?
        ORDER BY s.created_at DESC
        LIMIT ? OFFSET ?
        """,
        (ticker.upper(), limit, offset),
    ).fetchall()
    return [dict(r) for r in rows]


def export_sentiment_rows(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT
            COALESCE(a.published_at, s.created_at) AS timestamp,
            s.ticker AS ticker,
            s.score AS sentiment_score
        FROM sentiments s
        JOIN articles a ON a.id = s.article_id
        ORDER BY timestamp ASC
        """
    ).fetchall()
    return [dict(r) for r in rows]
