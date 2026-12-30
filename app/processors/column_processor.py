"""Feature B - keep only the allowed columns.

Columns are identified by their header name in the first row. The 11 allowed
columns are retained in their original relative (source) order; every other
column is removed. Cell values are never modified while filtering. When a header
appears multiple times, the first occurrence is kept so the result is exactly the
allowed set.
"""

from __future__ import annotations

from openpyxl.worksheet.worksheet import Worksheet

from app.services.excel_service import read_header_map

ALLOWED_COLUMNS: tuple[str, ...] = (
    "Summary",
    "Issue key",
    "Issue id",
    "Parent id",
    "Issue Type",
    "Status",
    "Assignee",
    "Reporter",
    "Labels",
    "Sprint",
    "Custom field (Story Points)",
)


class NoAllowedColumnsError(Exception):
    """Raised when none of the allowed columns are present in the worksheet."""


def remove_unwanted_columns(worksheet: Worksheet, header_row: int = 1) -> int:
    """Delete every column that is not in :data:`ALLOWED_COLUMNS`.

    Returns the number of removed columns. An effectively empty worksheet (no
    header values) is left untouched and yields ``0``. Raises
    :class:`NoAllowedColumnsError` if headers exist but none of the allowed
    columns are found, since deleting everything would destroy the sheet.
    """
    headers = read_header_map(worksheet, header_row)

    if not headers:
        # Empty worksheet / no header row: nothing meaningful to filter.
        return 0

    # Keep the first occurrence of each allowed header; sorted() preserves the
    # original relative order of the retained columns.
    keep_columns = sorted(
        headers[name] for name in ALLOWED_COLUMNS if name in headers
    )

    if not keep_columns:
        raise NoAllowedColumnsError(
            "None of the required columns were found; refusing to remove all columns."
        )

    keep_set = set(keep_columns)
    last_column = worksheet.max_column
    to_delete = [c for c in range(1, last_column + 1) if c not in keep_set]

    # Delete right-to-left so earlier indices stay valid.
    for column in reversed(to_delete):
        worksheet.delete_cols(column)

    return len(to_delete)
