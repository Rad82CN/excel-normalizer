"""Jira Excel Normalizer - a small cross-platform desktop app.

The package is split into thin layers:

* ``ui``         - PySide6 widgets (file selection, options, feedback).
* ``services``   - workbook loading/saving and orchestration.
* ``processors`` - the individual Excel transformations.
* ``models``     - plain data containers.
* ``utils``      - pure helpers (Persian text recovery, output paths, platform bits).

See ``docs/`` for the Persian corruption analysis and processing behaviour.
"""

__version__ = "1.0.0"
