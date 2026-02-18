from __future__ import annotations

import re

from app.models.entities import TickerMention

_PATTERN_DOLLAR = re.compile(r"\$([A-Z]{1,5}(?:\.[A-Z])?)\b")
_PATTERN_EXCHANGE = re.compile(r"\b(?:NASDAQ|NYSE|AMEX):([A-Z]{1,5})\b")
_PATTERN_DOT = re.compile(r"\b([A-Z]{1,5}\.[A-Z])\b")
_PATTERN_PLAIN = re.compile(r"\b([A-Z]{2,5})\b")

_STOPWORDS = {
    "THE",
    "AND",
    "FOR",
    "WITH",
    "FROM",
    "THIS",
    "THAT",
    "WILL",
    "NEWS",
    "MARKET",
    "STOCK",
    "SAID",
    "HAVE",
    "HAS",
    "USD",
}


def _to_mention(symbol: str, confidence: float, method: str) -> TickerMention:
    return TickerMention(ticker=symbol.upper(), confidence=confidence, method=method)


def extract_tickers(text: str) -> list[TickerMention]:
    seen: set[str] = set()
    found: list[TickerMention] = []

    def add(symbol: str, confidence: float, method: str) -> None:
        symbol = symbol.upper()
        if symbol in _STOPWORDS or len(symbol) < 2:
            return
        if symbol not in seen:
            seen.add(symbol)
            found.append(_to_mention(symbol, confidence, method))

    for m in _PATTERN_DOLLAR.findall(text or ""):
        add(m, 0.95, "regex_dollar")

    for m in _PATTERN_EXCHANGE.findall(text or ""):
        add(m, 0.9, "regex_exchange")

    for m in _PATTERN_DOT.findall(text or ""):
        add(m, 0.85, "regex_dot")

    for m in _PATTERN_PLAIN.findall(text or ""):
        if m.isupper() and m not in _STOPWORDS:
            add(m, 0.6, "regex_plain")

    return found
