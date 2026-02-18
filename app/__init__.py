"""Compatibility package to allow `python -m app.cli` without installation.

It extends the package search path to include `src/app`.
"""

from __future__ import annotations

from pathlib import Path
from pkgutil import extend_path

__path__ = extend_path(__path__, __name__)  # type: ignore[name-defined]
_src_app = Path(__file__).resolve().parent.parent / "src" / "app"
if _src_app.exists():
    __path__.append(str(_src_app))
