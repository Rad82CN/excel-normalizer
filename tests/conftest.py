"""Shared test fixtures and helpers.

Adds the project root to ``sys.path`` so tests can ``import app`` regardless of
how pytest is invoked, and provides small workbook builders used across suites.
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path

import openpyxl
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def to_mojibake(text: str) -> str:
    """Reproduce the export corruption: UTF-8 bytes decoded as Windows-1256."""
    return text.encode("utf-8").decode("cp1256")


@pytest.fixture
def mojibake() -> Callable[[str], str]:
    """Return the ``text -> mojibake`` helper."""
    return to_mojibake


@pytest.fixture
def make_workbook(tmp_path: Path) -> Callable[..., Path]:
    """Factory building an ``.xlsx`` file from headers and rows."""

    def _make(
        headers: Sequence[str],
        rows: Iterable[Sequence[object]] = (),
        *,
        name: str = "sample.xlsx",
        sheet_title: str = "Sheet1",
    ) -> Path:
        workbook = openpyxl.Workbook()
        worksheet = workbook.active
        worksheet.title = sheet_title
        if headers:
            worksheet.append(list(headers))
        for row in rows:
            worksheet.append(list(row))
        path = tmp_path / name
        workbook.save(path)
        return path

    return _make
