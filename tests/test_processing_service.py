"""End-to-end processing behaviour (no GUI)."""

from __future__ import annotations

from pathlib import Path

import openpyxl
import pytest

from app.models.options import ProcessingOptions
from app.processors.column_processor import ALLOWED_COLUMNS
from app.services.processing_service import ProcessingError, process_file

BOTH = ProcessingOptions(fix_summary=True, remove_columns=True)


def _write_mojibake_workbook(path: Path, mojibake) -> None:
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.append(["Summary", "Issue key", "Priority", "Assignee"])
    worksheet.append([mojibake("دیزاین چک"), "DC-1", "High", "ali"])
    workbook.save(path)


def test_missing_input_file_raises():
    with pytest.raises(ProcessingError):
        process_file(None, BOTH)


def test_nonexistent_path_raises(tmp_path):
    with pytest.raises(ProcessingError):
        process_file(tmp_path / "nope.xlsx", BOTH)


def test_no_operation_selected_raises(tmp_path):
    with pytest.raises(ProcessingError):
        process_file(tmp_path / "whatever.xlsx", ProcessingOptions())


def test_invalid_excel_file_raises(tmp_path):
    bad = tmp_path / "broken.xlsx"
    bad.write_bytes(b"this is not an xlsx file")
    with pytest.raises(ProcessingError):
        process_file(bad, BOTH)


def test_successful_run_writes_output_and_preserves_original(tmp_path, mojibake):
    source = tmp_path / "jira.xlsx"
    _write_mojibake_workbook(source, mojibake)
    original_bytes = source.read_bytes()
    original_mtime = source.stat().st_mtime_ns

    result = process_file(source, BOTH)

    # Original file untouched.
    assert source.read_bytes() == original_bytes
    assert source.stat().st_mtime_ns == original_mtime

    # Output exists next to the input with the processed suffix.
    assert result.output_path.exists()
    assert result.output_path.parent == source.parent
    assert result.output_path.name == "jira_processed.xlsx"

    # Output content: Summary fixed, only allowed columns kept.
    workbook = openpyxl.load_workbook(result.output_path)
    worksheet = workbook.active
    headers = [cell.value for cell in worksheet[1]]
    assert headers == ["Summary", "Issue key", "Assignee"]
    assert worksheet.cell(row=2, column=1).value == "دیزاین چک"
    assert result.fixed_cells == 1
    assert result.removed_columns == 1


def test_fix_summary_only(tmp_path, mojibake):
    source = tmp_path / "jira.xlsx"
    _write_mojibake_workbook(source, mojibake)

    result = process_file(source, ProcessingOptions(fix_summary=True))

    assert result.fixed_cells == 1
    assert result.removed_columns == 0
    workbook = openpyxl.load_workbook(result.output_path)
    assert [c.value for c in workbook.active[1]] == ["Summary", "Issue key", "Priority", "Assignee"]


def test_remove_columns_only(tmp_path, mojibake):
    source = tmp_path / "jira.xlsx"
    _write_mojibake_workbook(source, mojibake)

    result = process_file(source, ProcessingOptions(remove_columns=True))

    assert result.removed_columns == 1
    # The (still mojibaked) value is copied verbatim; filtering never rewrites cells.
    workbook = openpyxl.load_workbook(result.output_path)
    assert workbook.active.cell(row=2, column=1).value == mojibake("دیزاین چک")


def test_missing_summary_column_reports_error(tmp_path):
    source = tmp_path / "no_summary.xlsx"
    workbook = openpyxl.Workbook()
    workbook.active.append(["Issue key", "Status"])
    workbook.active.append(["DC-1", "Open"])
    workbook.save(source)

    with pytest.raises(ProcessingError):
        process_file(source, ProcessingOptions(fix_summary=True))


def test_other_sheets_are_preserved(tmp_path, mojibake):
    source = tmp_path / "multi.xlsx"
    workbook = openpyxl.Workbook()
    first = workbook.active
    first.title = "data"
    first.append(["Summary", "Issue key", "Priority"])
    first.append([mojibake("دیزاین"), "DC-1", "High"])
    helper = workbook.create_sheet("helper")
    helper.append(["reference", "columns"])
    workbook.save(source)

    result = process_file(source, BOTH)

    output = openpyxl.load_workbook(result.output_path)
    assert output.sheetnames == ["data", "helper"]
    assert [c.value for c in output["helper"][1]] == ["reference", "columns"]
    assert [c.value for c in output["data"][1]] == ["Summary", "Issue key"]


def test_output_never_overwrites_original_for_processed_input(tmp_path, mojibake):
    source = tmp_path / "jira_processed.xlsx"
    _write_mojibake_workbook(source, mojibake)
    original_bytes = source.read_bytes()

    result = process_file(source, ProcessingOptions(fix_summary=True))

    assert result.output_path.name == "jira_processed_processed.xlsx"
    assert source.read_bytes() == original_bytes
