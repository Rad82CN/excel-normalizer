"""Output path generation."""

from __future__ import annotations

from app.utils.paths import build_output_path


def test_simple_name(tmp_path):
    assert build_output_path(tmp_path / "report.xlsx").name == "report_processed.xlsx"


def test_output_is_sibling_of_input(tmp_path):
    source = tmp_path / "data" / "report.xlsx"
    assert build_output_path(source).parent == source.parent


def test_already_processed_name_does_not_target_input(tmp_path):
    source = tmp_path / "report_processed.xlsx"
    output = build_output_path(source)
    assert output != source
    assert output.name == "report_processed_processed.xlsx"


def test_never_equals_input(tmp_path):
    for name in ("a.xlsx", "a_processed.xlsx", "weird.name.xlsx"):
        source = tmp_path / name
        assert build_output_path(source) != source
