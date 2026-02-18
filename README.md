# wdb_Finance_News

Offline-capable Web Data Collection pipeline for finance news (FHNW wdb module).

## Features

- API ingestion (JSON + JSONPath extraction)
- RSS ingestion
- Web scraping (Playwright if available, offline HTML fallback otherwise)
- XPath parsing (lxml if available, stdlib fallback otherwise)
- Regex ticker extraction (`TSLA`, `$TSLA`, `NASDAQ:TSLA`, `AAPL.O`)
- Sentiment analysis (VADER-style baseline, optional FinBERT)
- SQLite persistence with deduplication
- REST API (`/articles`, `/tickers`, `/sentiment/{ticker}`, `/export/sentiment`)
- CLI orchestration
- Offline fixtures and tests
- CSV export + notebook for EDA

## Project Structure

- `src/app/`
- `src/app/api/`
- `src/app/db/`
- `src/app/models/`
- `src/app/ingest/`
- `src/app/enrich/`
- `src/app/nlp/`
- `src/app/services/`
- `src/app/utils/`
- `tests/`
- `tests/fixtures/`
- `notebooks/`
- `exports/`

## Installation

No external service or API key is required.

Optional full-stack dependencies (if internet access is available):

```bash
python3 -m pip install fastapi uvicorn httpx feedparser lxml playwright transformers
```

This repository still runs offline without these packages using built-in fallbacks.

## Run Pipeline

```bash
python -m app.cli ingest
```

## Run API

```bash
python -m app.cli serve
```

If FastAPI/Uvicorn is installed, it uses FastAPI. Otherwise it starts a fallback local HTTP server with the same endpoints.

## Run Tests

```bash
python -m pytest
```

A lightweight local pytest-compatible runner is included because external package installation may be unavailable in offline environments.

## Export Analysis

```bash
python -m app.cli export
```

Output file:

- `exports/sentiment_timeseries.csv`

Columns:

- `timestamp`
- `ticker`
- `sentiment_score`

## Endpoints

- `GET /articles?limit=50&offset=0`
- `GET /tickers`
- `GET /sentiment/{ticker}?limit=50&offset=0`
- `GET /export/sentiment`

## FHNW LO1–LO5 Coverage

- LO1: multi-source web data ingestion (API, RSS, scraping)
- LO2: extraction/transformation (JSONPath, XPath, regex, normalization)
- LO3: storage and data quality (SQLite schema, deduplication)
- LO4: enrichment/analytics (sentiment scoring, ticker-level outputs)
- LO5: reproducibility/engineering quality (CLI, API, tests, offline fixtures, exports)
