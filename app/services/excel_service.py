"""Workbook loading/saving and header discovery.

All direct ``openpyxl`` usage for I/O lives here so the processors stay focused
on transforming a single worksheet.
"""

from __future__ import annotations

from pathlib import Path

import openpyxl
from openpyxl.workbook.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet


class ExcelError(Exception):
    """Raised when a workbook cannot be read or is structurally unusable."""


def load_workbook(path: str | Path) -> Workbook:
    """Load an ``.xlsx`` workbook for editing.

    Raises :class:`ExcelError` for a missing path or an invalid/unreadable file.
    The original file on disk is opened read-only and is never modified here.
    """
    source = Path(path)
    if not source.exists():
        raise ExcelError(f"File not found: {source}")
    if not source.is_file():
        raise ExcelError(f"Not a file: {source}")

    try:
        return openpyxl.load_workbook(source, data_only=False, keep_links=False)
    except Exception as exc:  # openpyxl raises several unrelated exception types
        raise ExcelError(f"'{source.name}' is not a valid .xlsx file ({exc}).") from exc


def get_data_sheet(workbook: Workbook) -> Worksheet:
    """Return the first worksheet (the Jira data sheet)."""
    if not workbook.sheetnames:
        raise ExcelError("The workbook does not contain any worksheet.")
    return workbook[workbook.sheetnames[0]]


def read_header_map(worksheet: Worksheet, header_row: int = 1) -> dict[str, int]:
    """Map each header name in *header_row* to its (1-based) column index.

    Header text is stripped of surrounding whitespace. When a header name occurs
    more than once, the **first** occurrence wins. Empty headers are ignored.
    """
    headers: dict[str, int] = {}
    for cell in worksheet[header_row]:
        value = cell.value
        if not isinstance(value, str):
            continue
        name = value.strip()
        if name and name not in headers:
            headers[name] = cell.column
    return headers
