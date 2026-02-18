from __future__ import annotations

from typing import Any


class FinBERTAnalyzer:
    def __init__(self) -> None:
        self._pipe: Any | None = None
        self._available: bool | None = None

    def _load(self) -> None:
        if self._available is not None:
            return
        try:
            from transformers import pipeline  # type: ignore

            self._pipe = pipeline("sentiment-analysis", model="ProsusAI/finbert")
            self._available = True
        except Exception:
            self._available = False
            self._pipe = None

    def analyze(self, text: str) -> tuple[float, str, float] | None:
        self._load()
        if not self._available or not self._pipe:
            return None
        try:
            result = self._pipe(text[:512])[0]
            label_raw = str(result.get("label", "neutral")).lower()
            confidence = float(result.get("score", 0.5))
            if "positive" in label_raw:
                score = confidence
                label = "positive"
            elif "negative" in label_raw:
                score = -confidence
                label = "negative"
            else:
                score = 0.0
                label = "neutral"
            return score, label, confidence
        except Exception:
            return None


FINBERT = FinBERTAnalyzer()
