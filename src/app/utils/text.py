from __future__ import annotations

import re

_RE_HTML = re.compile(r"<[^>]+>")
_RE_WS = re.compile(r"\s+")


def strip_html(value: str) -> str:
    return _RE_HTML.sub(" ", value or "")


def normalize_whitespace(value: str) -> str:
    return _RE_WS.sub(" ", (value or "").strip())


def clean_text(value: str) -> str:
    return normalize_whitespace(strip_html(value or ""))
