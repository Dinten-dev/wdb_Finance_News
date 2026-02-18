from __future__ import annotations

import hashlib


def article_hash(url: str, normalized_title: str) -> str:
    payload = f"{(url or '').strip().lower()}|{(normalized_title or '').strip().lower()}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
