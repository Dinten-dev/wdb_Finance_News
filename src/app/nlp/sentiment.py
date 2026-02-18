from __future__ import annotations

from app.models.entities import SentimentResult
from app.nlp.finbert import FINBERT
from app.nlp.vader import vader_label, vader_score


def analyze_sentiments(text: str, ticker: str, enable_finbert: bool = True) -> list[SentimentResult]:
    score = vader_score(text)
    out = [
        SentimentResult(
            ticker=ticker.upper(),
            model="vader",
            score=score,
            label=vader_label(score),
            confidence=abs(score),
        )
    ]

    if enable_finbert:
        finbert = FINBERT.analyze(text)
        if finbert is not None:
            fb_score, fb_label, fb_conf = finbert
            out.append(
                SentimentResult(
                    ticker=ticker.upper(),
                    model="finbert",
                    score=fb_score,
                    label=fb_label,
                    confidence=fb_conf,
                )
            )
    return out
