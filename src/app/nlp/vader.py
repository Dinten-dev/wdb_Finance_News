from __future__ import annotations

import math
import re

_POSITIVE = {
    "gain",
    "gains",
    "beat",
    "beats",
    "bullish",
    "growth",
    "surge",
    "strong",
    "up",
    "record",
    "rally",
    "optimistic",
    "profit",
}
_NEGATIVE = {
    "loss",
    "losses",
    "miss",
    "misses",
    "bearish",
    "drop",
    "weak",
    "down",
    "risk",
    "warning",
    "decline",
    "lawsuit",
    "debt",
}
_WORD_RE = re.compile(r"[A-Za-z']+")


def vader_score(text: str) -> float:
    words = [w.lower() for w in _WORD_RE.findall(text or "")]
    if not words:
        return 0.0

    pos = sum(1 for w in words if w in _POSITIVE)
    neg = sum(1 for w in words if w in _NEGATIVE)

    raw = pos - neg
    if raw == 0:
        return 0.0

    score = raw / math.sqrt(len(words))
    return max(-1.0, min(1.0, score))


def vader_label(score: float) -> str:
    if score > 0.05:
        return "positive"
    if score < -0.05:
        return "negative"
    return "neutral"
