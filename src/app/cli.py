from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.api.fallback_server import serve_fallback_api
from app.api.main import create_app
from app.services.exporter import export_sentiment_timeseries
from app.services.pipeline import run_ingestion_pipeline
from app.utils.logging_config import get_logger


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Finance News Web Data Collection pipeline")
    parser.add_argument("--db-path", default="data/finance_news.db", help="SQLite database path")

    sub = parser.add_subparsers(dest="command", required=True)

    ingest = sub.add_parser("ingest", help="Run ingestion pipeline")
    ingest.add_argument("--fixtures-dir", default="tests/fixtures", help="Path to offline fixtures")
    ingest.add_argument("--online", action="store_true", help="Attempt online fetch before fixture fallback")
    ingest.add_argument("--api-url", default=None)
    ingest.add_argument("--rss-url", default=None)
    ingest.add_argument("--page-url", default=None)

    serve = sub.add_parser("serve", help="Serve API")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)

    export = sub.add_parser("export", help="Export sentiment CSV")
    export.add_argument("--output", default="exports/sentiment_timeseries.csv")

    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    logger = get_logger(__name__)
    db_path = Path(args.db_path)

    if args.command == "ingest":
        stats = run_ingestion_pipeline(
            db_path=db_path,
            fixtures_dir=args.fixtures_dir,
            force_offline=not args.online,
            api_url=args.api_url,
            rss_url=args.rss_url,
            page_url=args.page_url,
        )
        print(json.dumps(stats, indent=2))
        return

    if args.command == "export":
        output = export_sentiment_timeseries(db_path=db_path, output_path=args.output)
        print(json.dumps({"exported": str(output)}, indent=2))
        return

    if args.command == "serve":
        app = create_app(db_path=db_path)
        try:
            try:
                import uvicorn  # type: ignore
                from fastapi import FastAPI  # type: ignore

                if isinstance(app, FastAPI):
                    logger.info("Starting FastAPI server with uvicorn")
                    uvicorn.run(app, host=args.host, port=args.port)
                    return
            except Exception:
                pass

            logger.info("FastAPI/Uvicorn unavailable, starting fallback server")
            serve_fallback_api(db_path=db_path, host=args.host, port=args.port)
        except KeyboardInterrupt:
            logger.info("Server stopped by user")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
