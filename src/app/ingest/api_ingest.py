from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

from app.utils.jsonpath import extract_jsonpath
from app.utils.logging_config import get_logger
from app.utils.retry import retry_call


class APIIngestor:
    def __init__(self, timeout_seconds: float = 5.0, retries: int = 2) -> None:
        self.timeout_seconds = timeout_seconds
        self.retries = retries
        self.logger = get_logger(__name__)

    def _fetch_online(self, url: str) -> dict[str, Any]:
        def _download() -> dict[str, Any]:
            try:
                import httpx  # type: ignore

                with httpx.Client(timeout=self.timeout_seconds) as client:
                    response = client.get(url)
                    response.raise_for_status()
                    return response.json()
            except Exception:
                req = Request(url=url, headers={"User-Agent": "wdb-finance-news/0.1"})
                with urlopen(req, timeout=self.timeout_seconds) as response:  # noqa: S310
                    payload = response.read().decode("utf-8")
                    return json.loads(payload)

        return retry_call(_download, attempts=self.retries + 1)

    def _load_fixture(self, fixture_path: str | Path) -> dict[str, Any]:
        with Path(fixture_path).open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def fetch(
        self,
        url: str | None,
        fixture_path: str | Path,
        jsonpath_expr: str = "$.articles[*]",
        force_offline: bool = False,
    ) -> list[dict[str, Any]]:
        data: dict[str, Any]
        if url and not force_offline:
            try:
                data = self._fetch_online(url)
            except Exception as exc:
                self.logger.warning("API fetch failed (%s). Falling back to fixture.", exc)
                data = self._load_fixture(fixture_path)
        else:
            data = self._load_fixture(fixture_path)

        items = extract_jsonpath(data, jsonpath_expr)
        return [x for x in items if isinstance(x, dict)]
