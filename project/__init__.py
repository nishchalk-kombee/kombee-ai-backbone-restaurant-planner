from __future__ import annotations

from pathlib import Path

_PACKAGE_DIR = Path(__file__).resolve().parent.parent / "src" / "project"
if not _PACKAGE_DIR.exists():
    raise ImportError(f"Expected src/project package at {_PACKAGE_DIR}")

__path__ = [str(_PACKAGE_DIR)]

from .api.server import app

__all__ = ["app"]
