from __future__ import annotations

from typing import Any

from app.models.entities import ArticleNormalized
from app.utils.hash_utils import article_hash
from app.utils.text import clean_text
from app.utils.timeparse import parse_timestamp


def normalize_article(raw: dict[str, Any], source: str, source_type: str) -> ArticleNormalized | None:
    url = clean_text(str(raw.get("url") or raw.get("link") or ""))
    title = clean_text(str(raw.get("title") or raw.get("headline") or ""))
    body = clean_text(
        str(
            raw.get("body")
            or raw.get("summary")
            or raw.get("content")
            or raw.get("description")
            or raw.get("text")
            or ""
        )
    )
    published = parse_timestamp(
        str(raw.get("published_at") or raw.get("published") or raw.get("pubDate") or "").strip()
    )

    if not (url and title and body):
        return None

    url_hash = article_hash(url=url, normalized_title=title)
    return ArticleNormalized(
        source=source,
        source_type=source_type,
        url=url,
        url_hash=url_hash,
        title=title,
        body=body,
        published_at=published,
    )
