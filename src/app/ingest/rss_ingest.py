from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from app.utils.logging_config import get_logger
from app.utils.retry import retry_call


class RSSIngestor:
    def __init__(self, timeout_seconds: float = 5.0, retries: int = 2) -> None:
        self.timeout_seconds = timeout_seconds
        self.retries = retries
        self.logger = get_logger(__name__)

    def _download_feed(self, url: str) -> str:
        def _download() -> str:
            req = Request(url=url, headers={"User-Agent": "wdb-finance-news/0.1"})
            with urlopen(req, timeout=self.timeout_seconds) as response:  # noqa: S310
                return response.read().decode("utf-8", errors="replace")

        return retry_call(_download, attempts=self.retries + 1)

    def _parse_xml(self, xml_text: str) -> list[dict[str, Any]]:
        root = ElementTree.fromstring(xml_text)
        items = []
        for item in root.findall(".//item"):
            items.append(
                {
                    "title": (item.findtext("title") or "").strip(),
                    "summary": (item.findtext("description") or "").strip(),
                    "link": (item.findtext("link") or "").strip(),
                    "published": (item.findtext("pubDate") or "").strip(),
                }
            )
        return items

    def fetch(
        self,
        url: str | None,
        fixture_path: str | Path,
        force_offline: bool = False,
    ) -> list[dict[str, Any]]:
        xml_text = ""
        if url and not force_offline:
            try:
                xml_text = self._download_feed(url)
            except Exception as exc:
                self.logger.warning("RSS fetch failed (%s). Falling back to fixture.", exc)

        if not xml_text:
            xml_text = Path(fixture_path).read_text(encoding="utf-8")

        try:
            import feedparser  # type: ignore

            parsed = feedparser.parse(xml_text)
            entries = []
            for entry in parsed.entries:
                entries.append(
                    {
                        "title": getattr(entry, "title", ""),
                        "summary": getattr(entry, "summary", ""),
                        "link": getattr(entry, "link", ""),
                        "published": getattr(entry, "published", ""),
                    }
                )
            if entries:
                return entries
        except Exception:
            pass

        return self._parse_xml(xml_text)
