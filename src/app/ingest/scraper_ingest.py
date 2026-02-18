from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

from app.utils.logging_config import get_logger
from app.utils.retry import retry_call


class _FallbackHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._in_title = False
        self._in_p = False
        self.title_parts: list[str] = []
        self.body_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "title":
            self._in_title = True
        if tag == "p":
            self._in_p = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        if tag == "p":
            self._in_p = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        if self._in_p:
            self.body_parts.append(data)


class ScraperIngestor:
    def __init__(self, timeout_seconds: float = 8.0, retries: int = 2) -> None:
        self.timeout_seconds = timeout_seconds
        self.retries = retries
        self.logger = get_logger(__name__)

    def _fetch_html(self, url: str) -> str:
        def _online() -> str:
            try:
                from playwright.sync_api import sync_playwright  # type: ignore

                with sync_playwright() as p:
                    browser = p.chromium.launch(headless=True)
                    page = browser.new_page()
                    page.goto(url, timeout=int(self.timeout_seconds * 1000), wait_until="domcontentloaded")
                    html = page.content()
                    browser.close()
                    return html
            except Exception:
                req = Request(url=url, headers={"User-Agent": "wdb-finance-news/0.1"})
                with urlopen(req, timeout=self.timeout_seconds) as response:  # noqa: S310
                    return response.read().decode("utf-8", errors="replace")

        return retry_call(_online, attempts=self.retries + 1)

    def _parse_xpath(self, html: str) -> dict[str, Any]:
        try:
            from lxml import html as lxml_html  # type: ignore

            tree = lxml_html.fromstring(html)
            title = " ".join(tree.xpath("//title/text()")[:1]).strip()
            body_parts = tree.xpath("//article//p//text() | //p//text()")
            body = " ".join([x.strip() for x in body_parts if x and x.strip()])
            published = " ".join(
                tree.xpath("//time/@datetime | //meta[@property='article:published_time']/@content")[:1]
            ).strip()
            return {"title": title, "body": body, "published_at": published}
        except Exception:
            parser = _FallbackHTMLParser()
            parser.feed(html)
            return {
                "title": " ".join(x.strip() for x in parser.title_parts if x.strip()),
                "body": " ".join(x.strip() for x in parser.body_parts if x.strip()),
                "published_at": "",
            }

    def fetch(
        self,
        url: str | None,
        fixture_path: str | Path,
        force_offline: bool = False,
    ) -> list[dict[str, Any]]:
        html_text = ""
        resolved_url = url or "https://example.com/offline-article"

        if url and not force_offline:
            try:
                html_text = self._fetch_html(url)
            except Exception as exc:
                self.logger.warning("Scraper fetch failed (%s). Falling back to fixture.", exc)

        if not html_text:
            html_text = Path(fixture_path).read_text(encoding="utf-8")

        parsed = self._parse_xpath(html_text)
        parsed["url"] = resolved_url
        return [parsed]
