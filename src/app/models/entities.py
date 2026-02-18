from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(slots=True)
class ArticleNormalized:
    source: str
    source_type: str
    url: str
    url_hash: str
    title: str
    body: str
    published_at: Optional[str]


@dataclass(slots=True)
class TickerMention:
    ticker: str
    confidence: float
    method: str = "regex"


@dataclass(slots=True)
class SentimentResult:
    ticker: str
    model: str
    score: float
    label: str
    confidence: float
