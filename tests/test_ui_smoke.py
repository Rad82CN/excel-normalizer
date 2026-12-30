"""GUI smoke test (offscreen, no manual interaction)."""

from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication  # noqa: E402

from app.ui.main_window import MainWindow  # noqa: E402


@pytest.fixture(scope="module")
def qt_app():
    app = QApplication.instance() or QApplication([])
    yield app


def test_process_disabled_until_file_and_option(qt_app, make_workbook):
    window = MainWindow()
    assert window._process_button.isEnabled() is False

    path = make_workbook(["Summary", "Issue key"], [["a", "b"]])
    window.select_file(str(path))
    # A file alone is not enough.
    assert window._process_button.isEnabled() is False

    window._fix_summary_checkbox.setChecked(True)
    assert window._process_button.isEnabled() is True

    window._remove_columns_checkbox.setChecked(True)
    assert window._process_button.isEnabled() is True

    window._fix_summary_checkbox.setChecked(False)
    assert window._process_button.isEnabled() is True  # one option still selected

    window._remove_columns_checkbox.setChecked(False)
    assert window._process_button.isEnabled() is False  # nothing selected


def test_drop_area_only_accepts_xlsx(qt_app):
    from PySide6.QtCore import QMimeData, QUrl

    window = MainWindow()
    area = window._drop_area

    good = QMimeData()
    good.setUrls([QUrl.fromLocalFile("/tmp/file.xlsx")])
    assert area._local_xlsx_paths(good) == ["/tmp/file.xlsx"]

    bad = QMimeData()
    bad.setUrls([QUrl.fromLocalFile("/tmp/file.csv")])
    assert area._local_xlsx_paths(bad) == []
