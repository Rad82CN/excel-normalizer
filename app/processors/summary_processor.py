"""Feature A - make the Persian ``Summary`` column readable.

The ``Summary`` column is located by its header name in the first row. Each text
value is passed through :func:`app.utils.persian.fix_persian_text`, which undoes
a UTF-8 -> Windows-1256 encoding corruption. Characters and order are fully
preserved; already-correct and mixed Persian/English values are left intact.
"""

from __future__ import annotations

from openpyxl.worksheet.worksheet import Worksheet

from app.services.excel_service import read_header_map
from app.utils.persian import fix_persian_text

SUMMARY_HEADER = "Summary"


class MissingSummaryColumnError(Exception):
    """Raised when the worksheet has no ``Summary`` column."""


def fix_summary_column(worksheet: Worksheet, header_row: int = 1) -> int:
    """Repair Persian text in the ``Summary`` column.

    Returns the number of cells whose value changed. Raises
    :class:`MissingSummaryColumnError` when no ``Summary`` column is present.
    """
    headers = read_header_map(worksheet, header_row)
    column = headers.get(SUMMARY_HEADER)
    if column is None:
        raise MissingSummaryColumnError(
            f"No '{SUMMARY_HEADER}' column found in the first row."
        )

    fixed_count = 0
    for row in range(header_row + 1, worksheet.max_row + 1):
        cell = worksheet.cell(row=row, column=column)
        value = cell.value
        # Never touch formulas or non-string values.
        if not isinstance(value, str) or value.startswith("="):
            continue
        fixed = fix_persian_text(value)
        if fixed != value:
            cell.value = fixed
            fixed_count += 1

    return fixed_count
