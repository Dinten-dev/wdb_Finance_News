from __future__ import annotations

import csv
from pathlib import Path

from app.db.database import get_connection, init_db
from app.db.repository import export_sentiment_rows


def export_sentiment_timeseries(
    db_path: str | Path = "data/finance_news.db",
    output_path: str | Path = "exports/sentiment_timeseries.csv",
) -> Path:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    conn = get_connection(db_path)
    init_db(conn)
    rows = export_sentiment_rows(conn)
    conn.close()

    with out.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["timestamp", "ticker", "sentiment_score"])
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

    return out
