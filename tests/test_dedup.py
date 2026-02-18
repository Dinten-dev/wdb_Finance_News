from pathlib import Path
import tempfile

from app.db.database import get_connection, init_db
from app.db.repository import upsert_article
from app.models.entities import ArticleNormalized
from app.utils.hash_utils import article_hash


def test_dedup_by_url_and_title_hash() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_file = Path(tmp) / "test.db"
        conn = get_connection(db_file)
        init_db(conn)

        article = ArticleNormalized(
            source="api",
            source_type="api",
            url="https://example.com/a",
            title="TSLA news",
            body="content",
            published_at="2026-02-01T00:00:00+00:00",
            url_hash=article_hash("https://example.com/a", "TSLA news"),
        )

        _, inserted_1 = upsert_article(conn, article)
        _, inserted_2 = upsert_article(conn, article)

        conn.close()
        assert inserted_1 is True
        assert inserted_2 is False
