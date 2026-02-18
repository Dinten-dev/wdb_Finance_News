from __future__ import annotations

from dataclasses import dataclass
from typing import Any

try:
    from pydantic import BaseModel

    class ArticleOut(BaseModel):
        id: int
        source: str
        source_type: str
        url: str
        url_hash: str
        title: str
        body: str
        published_at: str | None
        created_at: str

    class TickerOut(BaseModel):
        ticker: str
        mentions: int

    class SentimentOut(BaseModel):
        id: int
        article_id: int
        ticker: str
        model: str
        score: float
        label: str
        confidence: float
        created_at: str
        title: str
        url: str
        published_at: str | None

except Exception:

    @dataclass(slots=True)
    class ArticleOut:
        id: int
        source: str
        source_type: str
        url: str
        url_hash: str
        title: str
        body: str
        published_at: str | None
        created_at: str

    @dataclass(slots=True)
    class TickerOut:
        ticker: str
        mentions: int

    @dataclass(slots=True)
    class SentimentOut:
        id: int
        article_id: int
        ticker: str
        model: str
        score: float
        label: str
        confidence: float
        created_at: str
        title: str
        url: str
        published_at: str | None


def rows_to_schema(rows: list[dict[str, Any]], cls: type[Any]) -> list[Any]:
    return [cls(**row) for row in rows]
