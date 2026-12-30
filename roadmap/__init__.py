"""Expose the local adapter without shadowing the third-party packaging module."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
__path__.append(str(ROOT / "packaging"))
