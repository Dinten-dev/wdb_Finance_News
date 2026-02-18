from __future__ import annotations

import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def retry_call(
    func: Callable[[], T],
    attempts: int = 3,
    delay_seconds: float = 0.5,
    backoff: float = 2.0,
) -> T:
    last_error: Exception | None = None
    wait = delay_seconds
    for attempt in range(1, attempts + 1):
        try:
            return func()
        except Exception as exc:  # pragma: no cover - exercised by integration tests
            last_error = exc
            if attempt == attempts:
                break
            time.sleep(wait)
            wait *= backoff
    if last_error is not None:
        raise last_error
    raise RuntimeError("retry_call reached an unexpected state")
