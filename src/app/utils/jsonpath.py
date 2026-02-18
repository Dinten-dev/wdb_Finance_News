from __future__ import annotations

import re
from typing import Any

_TOKEN_RE = re.compile(r"([A-Za-z0-9_\-]+)(?:\[(\*|\d+)\])?")


def _step(nodes: list[Any], token: str, index: str | None) -> list[Any]:
    out: list[Any] = []
    for node in nodes:
        if not isinstance(node, dict):
            continue
        if token not in node:
            continue
        value = node[token]
        if index is None:
            out.append(value)
            continue
        if not isinstance(value, list):
            continue
        if index == "*":
            out.extend(value)
        else:
            idx = int(index)
            if 0 <= idx < len(value):
                out.append(value[idx])
    return out


def extract_jsonpath(data: Any, expression: str) -> list[Any]:
    """Minimal JSONPath extractor supporting expressions like $.a.b[*].c."""
    if expression == "$":
        return [data]
    if not expression.startswith("$."):
        raise ValueError(f"Unsupported JSONPath expression: {expression}")

    tokens = expression[2:].split(".")
    nodes: list[Any] = [data]

    for raw in tokens:
        m = _TOKEN_RE.fullmatch(raw)
        if not m:
            raise ValueError(f"Unsupported JSONPath token: {raw}")
        token, idx = m.group(1), m.group(2)
        nodes = _step(nodes, token, idx)
        if not nodes:
            return []

    return nodes
