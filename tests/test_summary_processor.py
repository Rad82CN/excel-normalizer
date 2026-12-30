"""Feature A processor - column location and cell updates."""

from __future__ import annotations

import pytest
from openpyxl import Workbook

from app.processors.summary_processor import (
    MissingSummaryColumnError,
    fix_summary_column,
)


def _worksheet(headers, rows=()):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.append(list(headers))
    for row in rows:
        worksheet.append(list(row))
    return worksheet


def test_fixes_values_in_summary_column(mojibake):
    text = "دیزاین چک"
    worksheet = _worksheet(
        ["Issue key", "Summary", "Status"],
        rows=[["DC-1", mojibake(text), "Open"], ["DC-2", mojibake("تست نهایی"), "Done"]],
    )

    count = fix_summary_column(worksheet)

    assert count == 2
    assert worksheet.cell(row=2, column=2).value == text
    assert worksheet.cell(row=3, column=2).value == "تست نهایی"
    # Other columns are untouched.
    assert worksheet.cell(row=2, column=1).value == "DC-1"


def test_missing_summary_column_raises():
    worksheet = _worksheet(["Issue key", "Status"], rows=[["DC-1", "Open"]])

    with pytest.raises(MissingSummaryColumnError):
        fix_summary_column(worksheet)


def test_non_string_and_formula_cells_are_untouched(mojibake):
    worksheet = _worksheet(
        ["Summary"],
        rows=[[123], [None], ["=A1"], [mojibake("سلام دنیا")]],
    )

    count = fix_summary_column(worksheet)

    assert count == 1
    assert worksheet.cell(row=2, column=1).value == 123
    assert worksheet.cell(row=3, column=1).value is None
    assert worksheet.cell(row=4, column=1).value == "=A1"
    assert worksheet.cell(row=5, column=1).value == "سلام دنیا"


def test_already_correct_and_ascii_are_not_counted(mojibake):
    worksheet = _worksheet(
        ["Summary"],
        rows=[["سلام دنیا"], ["Design Check"], [mojibake("دیزاین")]],
    )

    count = fix_summary_column(worksheet)

    assert count == 1
    assert worksheet.cell(row=2, column=1).value == "سلام دنیا"
    assert worksheet.cell(row=3, column=1).value == "Design Check"
