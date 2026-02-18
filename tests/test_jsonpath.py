from app.utils.jsonpath import extract_jsonpath


def test_jsonpath_extract_articles_array() -> None:
    payload = {
        "meta": {"count": 2},
        "articles": [{"title": "a"}, {"title": "b"}],
    }
    results = extract_jsonpath(payload, "$.articles[*]")
    assert len(results) == 2
    assert results[0]["title"] == "a"


def test_jsonpath_extract_nested_node() -> None:
    payload = {"data": {"items": [{"id": 1}, {"id": 2}]}}
    results = extract_jsonpath(payload, "$.data.items[1]")
    assert results == [{"id": 2}]
