from app.enrich.normalizer import normalize_article


def test_normalization_cleans_text_and_timestamp() -> None:
    raw = {
        "url": " https://example.com/item ",
        "title": "<b> TSLA  rally </b>",
        "body": "<p>Strong   growth</p>\n<p>and profit.</p>",
        "published_at": "2026-02-01T12:00:00Z",
    }
    article = normalize_article(raw, source="test", source_type="api")
    assert article is not None
    assert article.title == "TSLA rally"
    assert article.body == "Strong growth and profit."
    assert article.published_at is not None and article.published_at.endswith("+00:00")
    assert len(article.url_hash) == 64
