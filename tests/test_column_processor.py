"""Feature B - column filtering."""

from __future__ import annotations

import openpyxl
import pytest
from openpyxl import Workbook

from app.processors.column_processor import (
    ALLOWED_COLUMNS,
    NoAllowedColumnsError,
    remove_unwanted_columns,
)

EXTRA_COLUMNS = ["Project key", "Priority", "Description", "Custom field (Rank)"]


def _worksheet(headers, rows=()):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.append(list(headers))
    for row in rows:
        worksheet.append(list(row))
    return worksheet


def _read_headers(worksheet):
    return [cell.value for cell in worksheet[1]]


def test_keeps_all_allowed_columns_and_removes_extras():
    headers = list(ALLOWED_COLUMNS) + EXTRA_COLUMNS
    worksheet = _worksheet(headers, rows=[list(range(len(headers)))])

    removed = remove_unwanted_columns(worksheet)

    assert removed == len(EXTRA_COLUMNS)
    assert _read_headers(worksheet) == list(ALLOWED_COLUMNS)


def test_different_input_order_is_preserved():
    headers = ["Priority", "Status", "Summary", "Issue key", "Reporter", "Labels"]
    worksheet = _worksheet(headers, rows=[["P1", "Open", "سلام دنیا", "DC-1", "ali", "bug"]])

    remove_unwanted_columns(worksheet)

    assert _read_headers(worksheet) == ["Status", "Summary", "Issue key", "Reporter", "Labels"]
    assert worksheet.cell(row=2, column=2).value == "سلام دنیا"


def test_missing_allowed_columns_are_handled_safely():
    # Only a subset of the allowed columns exists, plus extras.
    headers = ["Summary", "Issue key", "Priority", "Assignee"]
    worksheet = _worksheet(headers, rows=[["a", "b", "c", "d"]])

    removed = remove_unwanted_columns(worksheet)

    assert removed == 1
    assert _read_headers(worksheet) == ["Summary", "Issue key", "Assignee"]


def test_values_are_not_modified_while_filtering():
    headers = ["Summary", "Issue key", "Priority"]
    worksheet = _worksheet(headers, rows=[["سلام", "DC-1", "P1"], ["دنیا", "DC-2", "P2"]])

    remove_unwanted_columns(worksheet)

    assert worksheet.cell(row=2, column=1).value == "سلام"
    assert worksheet.cell(row=3, column=1).value == "دنیا"
    assert worksheet.cell(row=2, column=2).value == "DC-1"


def test_empty_worksheet_is_untouched():
    worksheet = openpyxl.Workbook().active

    removed = remove_unwanted_columns(worksheet)

    assert removed == 0
    assert worksheet.max_row == 1


def test_duplicate_allowed_headers_keep_first_occurrence():
    headers = ["Summary", "Sprint", "Issue key", "Sprint", "Sprint"]
    worksheet = _worksheet(headers, rows=[["s", "first", "DC-1", "second", "third"]])

    remove_unwanted_columns(worksheet)

    assert _read_headers(worksheet) == ["Summary", "Sprint", "Issue key"]
    assert worksheet.cell(row=2, column=2).value == "first"


def test_header_whitespace_is_trimmed_when_matching():
    headers = [" Summary ", "Issue key", "Priority"]
    worksheet = _worksheet(headers, rows=[["s", "DC-1", "P1"]])

    remove_unwanted_columns(worksheet)

    assert _read_headers(worksheet) == [" Summary ", "Issue key"]


def test_no_allowed_columns_raises_instead_of_deleting_everything():
    headers = ["Foo", "Bar", "Baz"]
    worksheet = _worksheet(headers, rows=[["1", "2", "3"]])

    with pytest.raises(NoAllowedColumnsError):
        remove_unwanted_columns(worksheet)

    assert _read_headers(worksheet) == headers  # untouched
