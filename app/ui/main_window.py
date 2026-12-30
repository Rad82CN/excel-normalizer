"""Main application window.

Thin layer: it collects a file path and the selected options, delegates the work
to :mod:`app.services.processing_service`, and reports the outcome. No Excel
logic lives here.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.models.options import ProcessingOptions
from app.services.processing_service import ProcessingError, process_file
from app.utils.platform import open_in_file_manager

SUPPORTED_SUFFIXES = {".xlsx"}


class DropArea(QFrame):
    """A clickable, drop-enabled area that emits the chosen file path."""

    fileSelected = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setAcceptDrops(True)
        self.setObjectName("dropArea")
        self.setMinimumHeight(110)

        layout = QVBoxLayout(self)
        self._label = QLabel("Drag & drop an Excel file here, or click to browse")
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setWordWrap(True)
        layout.addWidget(self._label)

        self._set_active(False)

    # -- selection ---------------------------------------------------------
    def _browse(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Select an Excel file", "", "Excel workbooks (*.xlsx)"
        )
        if path:
            self.fileSelected.emit(path)

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt naming)
        if event.button() == Qt.MouseButton.LeftButton:
            self._browse()

    # -- drag & drop -------------------------------------------------------
    @staticmethod
    def _local_xlsx_paths(mime_data) -> list[str]:
        if not mime_data.hasUrls():
            return []
        return [
            url.toLocalFile()
            for url in mime_data.urls()
            if url.isLocalFile()
            and Path(url.toLocalFile()).suffix.lower() in SUPPORTED_SUFFIXES
        ]

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:  # noqa: N802
        if self._local_xlsx_paths(event.mimeData()):
            event.acceptProposedAction()
            self._set_active(True)

    def dragLeaveEvent(self, event) -> None:  # noqa: N802
        self._set_active(False)

    def dropEvent(self, event: QDropEvent) -> None:  # noqa: N802
        self._set_active(False)
        paths = self._local_xlsx_paths(event.mimeData())
        if paths:
            event.acceptProposedAction()
            self.fileSelected.emit(paths[0])  # only the first file is processed

    def _set_active(self, active: bool) -> None:
        self.setProperty("dragActive", "true" if active else "false")
        self.style().unpolish(self)
        self.style().polish(self)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Jira Excel Normalizer")
        self.setMinimumWidth(520)

        self._input_path: Path | None = None
        self._output_path: Path | None = None

        self._build_ui()
        self._apply_styles()
        self._refresh_action_state()

    # -- construction ------------------------------------------------------
    def _build_ui(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("Jira Excel Normalizer")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel("Clean up Jira-exported .xlsx files. The original is never modified.")
        subtitle.setObjectName("subtitle")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        self._drop_area = DropArea()
        self._drop_area.fileSelected.connect(self.select_file)
        layout.addWidget(self._drop_area)

        self._file_label = QLabel("No file selected")
        self._file_label.setObjectName("fileLabel")
        self._file_label.setWordWrap(True)
        layout.addWidget(self._file_label)

        self._fix_summary_checkbox = QCheckBox("Fix Persian Summary")
        self._remove_columns_checkbox = QCheckBox("Remove unwanted columns")
        for checkbox in (self._fix_summary_checkbox, self._remove_columns_checkbox):
            checkbox.stateChanged.connect(self._refresh_action_state)
            layout.addWidget(checkbox)

        actions = QHBoxLayout()
        self._process_button = QPushButton("Process")
        self._process_button.clicked.connect(self.process)
        self._open_folder_button = QPushButton("Open output folder")
        self._open_folder_button.clicked.connect(self._open_output_folder)
        actions.addWidget(self._process_button)
        actions.addWidget(self._open_folder_button)
        layout.addLayout(actions)

        self._progress = QProgressBar()
        self._progress.setRange(0, 0)  # indeterminate
        self._progress.setVisible(False)
        layout.addWidget(self._progress)

        self._status_label = QLabel("")
        self._status_label.setObjectName("statusLabel")
        self._status_label.setWordWrap(True)
        layout.addWidget(self._status_label)

        layout.addStretch(1)

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            #title { font-size: 20px; font-weight: bold; }
            #subtitle { color: #555; }
            #fileLabel { color: #333; font-weight: bold; }
            #statusLabel { color: #333; }
            #dropArea {
                border: 2px dashed #9aa0a6;
                border-radius: 8px;
                background: #fafafa;
            }
            #dropArea[dragActive="true"] {
                border-color: #1a73e8;
                background: #e8f0fe;
            }
            """
        )

    # -- state -------------------------------------------------------------
    def select_file(self, path: str) -> None:
        """Record the chosen input file (from drop or file dialog)."""
        candidate = Path(path)
        if candidate.suffix.lower() not in SUPPORTED_SUFFIXES:
            self._show_error("Only .xlsx files are supported.")
            return
        if not candidate.is_file():
            self._show_error(f"File not found: {candidate}")
            return

        self._input_path = candidate
        self._output_path = None
        self._file_label.setText(f"Selected: {candidate.name}")
        self._set_status("")
        self._refresh_action_state()

    def _selected_options(self) -> ProcessingOptions:
        return ProcessingOptions(
            fix_summary=self._fix_summary_checkbox.isChecked(),
            remove_columns=self._remove_columns_checkbox.isChecked(),
        )

    def _refresh_action_state(self) -> None:
        has_file = self._input_path is not None
        has_option = self._selected_options().any_selected()
        self._process_button.setEnabled(has_file and has_option)
        self._open_folder_button.setEnabled(self._output_path is not None)

    # -- processing --------------------------------------------------------
    def process(self) -> None:
        self._set_busy(True)
        try:
            result = process_file(self._input_path, self._selected_options())
        except ProcessingError as exc:
            self._set_busy(False)
            self._show_error(str(exc))
            return
        except Exception as exc:  # pragma: no cover - unexpected safety net
            self._set_busy(False)
            self._show_error(f"Unexpected error: {exc}")
            return

        self._output_path = result.output_path
        self._set_busy(False)
        self._refresh_action_state()
        self._set_status(f"Success: {result.summary_text()}")
        self._show_info(
            "Processing complete",
            f"{result.summary_text()}\n\nOutput:\n{result.output_path}",
        )

    def _set_busy(self, busy: bool) -> None:
        self._progress.setVisible(busy)
        if busy:
            self._process_button.setEnabled(False)
            self._open_folder_button.setEnabled(False)
            self._set_status("Processing…")
            QApplication.processEvents()
        else:
            self._refresh_action_state()

    def _open_output_folder(self) -> None:
        if self._output_path is not None:
            open_in_file_manager(self._output_path)

    # -- feedback ----------------------------------------------------------
    def _set_status(self, text: str) -> None:
        self._status_label.setText(text)

    def _show_info(self, title: str, message: str) -> None:
        QMessageBox.information(self, title, message)

    def _show_error(self, message: str) -> None:
        self._set_status(f"Error: {message}")
        QMessageBox.critical(self, "Error", message)
