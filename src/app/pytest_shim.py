from __future__ import annotations

import importlib.util
import inspect
import sys
import traceback
from pathlib import Path
from types import ModuleType


class TestFailure(Exception):
    pass


def _load_module(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load test file: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _iter_tests(module: ModuleType):
    for name, obj in inspect.getmembers(module):
        if name.startswith("test_") and inspect.isfunction(obj):
            yield f"{module.__name__}.{name}", obj


def main() -> int:
    root = Path.cwd()
    test_files = sorted((root / "tests").glob("test_*.py"))

    if not test_files:
        print("No tests found.")
        return 0

    passed = 0
    failed = 0

    for path in test_files:
        module = _load_module(path)
        for test_name, test_func in _iter_tests(module):
            try:
                test_func()
                passed += 1
                print(f"PASS {test_name}")
            except Exception as exc:  # pragma: no cover
                failed += 1
                print(f"FAIL {test_name}: {exc}")
                traceback.print_exc()

    print(f"\nSummary: {passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
