"""Platform-dependent behaviour, kept in one place.

Qt's ``QDesktopServices`` already abstracts "open this folder in the file
manager" across Windows, macOS and Linux, so no ``sys.platform`` branching is
needed here.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices


def open_in_file_manager(path: str | Path) -> bool:
    """Open *path* (a file or directory) in the OS file manager.

    Returns ``True`` if the request was accepted. Passing a file opens its
    containing folder on most platforms.
    """
    target = Path(path)
    if target.is_file():
        target = target.parent
    return QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))
