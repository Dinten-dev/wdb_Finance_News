from __future__ import annotations

import json
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from app.api.handlers import (
    export_sentiment_handler,
    get_articles_handler,
    get_sentiment_handler,
    get_tickers_handler,
)
from app.utils.logging_config import get_logger


def _json_response(handler: BaseHTTPRequestHandler, status: int, payload: dict) -> None:
    data = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    handler.wfile.write(data)


class LocalThreadingHTTPServer(ThreadingHTTPServer):
    """Avoid reverse-DNS lookups during bind in restricted/offline environments."""

    def server_bind(self) -> None:
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind(self.server_address)
        self.server_address = self.socket.getsockname()
        self.server_name = str(self.server_address[0])
        self.server_port = int(self.server_address[1])


def serve_fallback_api(db_path: str | Path, host: str = "127.0.0.1", port: int = 8000) -> None:
    logger = get_logger(__name__)
    db_path = str(db_path)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            q = parse_qs(parsed.query)
            limit = int(q.get("limit", ["50"])[0])
            offset = int(q.get("offset", ["0"])[0])

            try:
                if parsed.path == "/articles":
                    _json_response(self, 200, get_articles_handler(db_path, limit=limit, offset=offset))
                    return
                if parsed.path == "/tickers":
                    _json_response(self, 200, get_tickers_handler(db_path))
                    return
                if parsed.path.startswith("/sentiment/"):
                    ticker = parsed.path.split("/", 2)[2]
                    _json_response(
                        self,
                        200,
                        get_sentiment_handler(db_path, ticker=ticker, limit=limit, offset=offset),
                    )
                    return
                if parsed.path == "/export/sentiment":
                    _json_response(self, 200, export_sentiment_handler(db_path))
                    return
                _json_response(self, 404, {"error": "not found"})
            except Exception as exc:  # pragma: no cover - network handling path
                _json_response(self, 500, {"error": str(exc)})

        def log_message(self, format: str, *args: object) -> None:  # noqa: A003
            logger.info("API %s", format % args)

    server = LocalThreadingHTTPServer((host, port), Handler)
    logger.info("Starting fallback API server at http://%s:%s", host, port)
    logger.info("Endpoints: /articles, /tickers, /sentiment/{ticker}, /export/sentiment")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Stopping fallback API server")
    finally:
        server.server_close()
