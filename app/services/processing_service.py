"""Orchestrates the user-selected operations into one processing run.

Deliberately simple: load the first worksheet, run the selected processors in a
fixed order, then save next to the original. The original file is only ever
read.
"""

from __future__ import annotations

from pathlib import Path

from app.models.options import ProcessingOptions, ProcessingResult
from app.processors import column_processor, summary_processor
from app.services import excel_service
from app.utils.paths import build_output_path


class ProcessingError(Exception):
    """Raised when a run cannot be completed. The message is user-facing."""


def process_file(
    input_path: str | Path | None, options: ProcessingOptions
) -> ProcessingResult:
    """Run *options* against *input_path* and write ``<name>_processed.xlsx``.

    Raises :class:`ProcessingError` for any user-correctable problem (no file,
    no operation selected, invalid workbook, missing required columns).
    """
    if not input_path:
        raise ProcessingError("No input file selected.")

    if not options.any_selected():
        raise ProcessingError("Select at least one operation before processing.")

    source = Path(input_path)
    output = build_output_path(source)

    # Safety net: never target the original file.
    if output.resolve() == source.resolve():
        raise ProcessingError("Refusing to overwrite the original file.")

    try:
        workbook = excel_service.load_workbook(source)
        worksheet = excel_service.get_data_sheet(workbook)
    except excel_service.ExcelError as exc:
        raise ProcessingError(str(exc)) from exc

    applied: list[str] = []
    notes: list[str] = []
    fixed_cells = 0
    removed_columns = 0

    try:
        if options.fix_summary:
            fixed_cells = summary_processor.fix_summary_column(worksheet)
            applied.append("Fix Persian Summary")

        if options.remove_columns:
            removed_columns = column_processor.remove_unwanted_columns(worksheet)
            applied.append("Remove unwanted columns")
    except (
        summary_processor.MissingSummaryColumnError,
        column_processor.NoAllowedColumnsError,
    ) as exc:
        raise ProcessingError(str(exc)) from exc

    # Open the output on the processed sheet rather than whatever tab the
    # original happened to store as active.
    try:
        workbook.active = workbook.sheetnames.index(worksheet.title)
    except ValueError:  # pragma: no cover - title always present
        pass

    try:
        workbook.save(output)
    except OSError as exc:
        raise ProcessingError(f"Could not write output file: {exc}") from exc

    return ProcessingResult(
        input_path=source,
        output_path=output,
        applied=applied,
        fixed_cells=fixed_cells,
        removed_columns=removed_columns,
        notes=notes,
    )
