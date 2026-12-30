"""Optional integration test against the real Jira export, when present.

Skipped automatically when the sample is not available (e.g. in CI).
"""

from __future__ import annotations

import shutil
from pathlib import Path

import openpyxl
import pytest

from app.models.options import ProcessingOptions
from app.processors.column_processor import ALLOWED_COLUMNS
from app.services.processing_service import process_file
from app.utils.persian import fix_persian_text

SAMPLE = Path.home() / "Downloads" / "Rad.xlsx"

pytestmark = pytest.mark.skipif(not SAMPLE.exists(), reason="sample Rad.xlsx not available")


def test_real_sample_is_normalised(tmp_path):
    source = tmp_path / "Rad.xlsx"
    shutil.copy(SAMPLE, source)
    original_bytes = source.read_bytes()

    result = process_file(source, ProcessingOptions(fix_summary=True, remove_columns=True))

    # Original untouched.
    assert source.read_bytes() == original_bytes
    assert result.fixed_cells > 0
    assert result.removed_columns > 0

    workbook = openpyxl.load_workbook(result.output_path)
    # The Jira data sheet is the first worksheet; the second sheet is a helper
    # and is left untouched.
    worksheet = workbook[workbook.sheetnames[0]]

    headers = [cell.value for cell in worksheet[1]]
    assert headers == list(ALLOWED_COLUMNS)

    # Every Summary cell that the fixer can recover must be recovered: a second
    # pass over the output must change nothing. (The single cell in the sample
    # whose source bytes are already invalid is left unchanged by design.)
    summary_values = [
        worksheet.cell(row=row, column=1).value
        for row in range(2, worksheet.max_row + 1)
    ]
    fixable_after_processing = [
        value
        for value in summary_values
        if isinstance(value, str) and fix_persian_text(value) != value
    ]
    assert fixable_after_processing == []
