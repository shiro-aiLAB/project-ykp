"""Import shim for running the src-layout package from the repository root."""

from __future__ import annotations

from pathlib import Path

_src_package = Path(__file__).resolve().parents[1] / "src" / "ykp"
if _src_package.is_dir():
    __path__.append(str(_src_package))
