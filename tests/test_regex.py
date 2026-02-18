from app.enrich.ticker_extractor import extract_tickers


def test_regex_ticker_extraction_variants() -> None:
    text = "TSLA rose. $AAPL gained. NASDAQ:NVDA rallied. AAPL.O also moved."
    mentions = extract_tickers(text)
    symbols = {m.ticker for m in mentions}
    assert "TSLA" in symbols
    assert "AAPL" in symbols
    assert "NVDA" in symbols
    assert "AAPL.O" in symbols
