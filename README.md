# Jira Excel Normalizer

A small cross-platform desktop application (Windows 10/11 and Ubuntu Linux) for
cleaning up Jira-exported Excel files. Point it at an `.xlsx`, tick the
operations you want, and it writes a new normalised file next to the original.
**The original file is never modified.**

Built with **Python 3.11+**, **PySide6**, **openpyxl**, **PyInstaller** and
**pytest**.

## Features

- **Drag & drop** or **file picker** to choose an `.xlsx` file.
- Two independent operations, usable alone or together:
  - **Fix Persian Summary** — recovers Persian text that was corrupted by a
    UTF-8 → Windows-1256 encoding mistake in the export. Characters and order are
    preserved; English, numbers, punctuation and URLs are untouched. See
    [`docs/persian_summary_investigation.md`](docs/persian_summary_investigation.md).
  - **Remove unwanted columns** — keeps only these 11 columns, in their original
    order: `Summary`, `Issue key`, `Issue id`, `Parent id`, `Issue Type`,
    `Status`, `Assignee`, `Reporter`, `Labels`, `Sprint`,
    `Custom field (Story Points)`.
- Clear success / error messages and status feedback.
- Output written as `<name>_processed.xlsx` in the input file's folder.
- Processes only the first worksheet and preserves all other sheets and
  workbook data.

Behaviour details: [`docs/processing_behavior.md`](docs/processing_behavior.md).

## Technology stack

| Concern       | Choice            |
| ------------- | ----------------- |
| Language      | Python 3.11+      |
| GUI           | PySide6 (Qt 6)    |
| Excel         | openpyxl          |
| Packaging     | PyInstaller       |
| Tests         | pytest            |

## Project structure

```
excel-normalizer/
├── app/
│   ├── main.py                     # entry point (QApplication + window)
│   ├── ui/main_window.py           # GUI: drop area, checkboxes, feedback
│   ├── services/
│   │   ├── excel_service.py        # workbook load/save, header discovery
│   │   └── processing_service.py   # orchestrates selected operations
│   ├── processors/
│   │   ├── summary_processor.py    # Feature A
│   │   └── column_processor.py     # Feature B
│   ├── models/options.py           # options + result dataclasses
│   └── utils/
│       ├── persian.py              # Persian text recovery (pure)
│       ├── paths.py                # output path generation
│       └── platform.py             # open folder in file manager
├── tests/                          # pytest suite (no GUI required)
├── docs/                           # investigation + behaviour notes
├── packaging/                      # PyInstaller spec + build scripts
├── .github/workflows/              # Windows build workflow
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
└── run.py                          # launch script (also the PyInstaller entry)
```

## Ubuntu installation

Requires Python 3.11+ and a few system libraries that ship with desktop Ubuntu
(needed by Qt).

```bash
cd excel-normalizer

# Create and activate a virtual environment.
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies.
pip install --upgrade pip
pip install -r requirements-dev.txt   # includes runtime deps + test/build tools
```

> If `python3 -m venv` reports that `ensurepip` is missing (common on minimal
> Ubuntu installs), either install the venv package:
> `sudo apt install python3.12-venv`, or create the environment without pip and
> bootstrap it:
> ```bash
> python3 -m venv --without-pip .venv
> curl -fsSL https://bootstrap.pypa.io/get-pip.py -o get-pip.py
> .venv/bin/python get-pip.py
> .venv/bin/python -m pip install -r requirements-dev.txt
> ```

## Development and run (Ubuntu)

```bash
source .venv/bin/activate
python run.py            # or: python -m app.main
```

The window opens. Drag an `.xlsx` onto the drop area (or click it), tick one or
both operations, and press **Process**.

## Run the automated tests

```bash
source .venv/bin/activate
pytest
```

Tests use temporary files and fixtures and need no manual GUI interaction. A GUI
smoke test runs offscreen automatically. If a sample `~/Downloads/Rad.xlsx`
exists, an additional integration test runs against it; otherwise it is skipped.

## Build a standalone Linux executable

```bash
source .venv/bin/activate
bash packaging/build_linux.sh
```

The result is a self-contained folder at:

```
dist/excel-normalizer/
```

Run it directly:

```bash
./dist/excel-normalizer/excel-normalizer
```

(You can also build manually with
`pyinstaller --noconfirm --clean packaging/excel-normalizer.spec`.)

> PyInstaller does **not** cross-compile. A Linux executable must be built on
> Linux and a Windows `.exe` must be built on Windows.

## Build the Windows `.exe` (GitHub Actions)

Windows executables are built on a real Windows runner, not on Linux.

1. Push the repository to GitHub.
2. The workflow [`.github/workflows/build-windows.yml`](.github/workflows/build-windows.yml)
   runs on `windows-latest` on every push/PR (and can be started manually from the
   **Actions** tab → *Build Windows executable* → **Run workflow**).
3. It installs dependencies, runs the test suite, builds the executable with
   PyInstaller, and uploads the result as the artifact
   **`excel-normalizer-windows`**.

### Download and run the `.exe`

1. Open the repository's **Actions** tab and select the latest successful
   *Build Windows executable* run.
2. Download the **`excel-normalizer-windows`** artifact and unzip it.
3. Run `excel-normalizer.exe` from inside the extracted folder (keep the whole
   folder together — one-folder builds need their bundled files).

Building locally on Windows is also possible:

```powershell
pip install -r requirements-dev.txt
powershell -ExecutionPolicy Bypass -File packaging\build_windows.ps1
# -> dist\excel-normalizer\excel-normalizer.exe
```

## Known limitations

- MVP handles `.xlsx` only (not `.xls` or `.csv`).
- Only the first worksheet is processed; other sheets are left unchanged.
- PyInstaller packages can be large (PySide6/Qt is heavy).
- openpyxl preserves cell values, styles, sheet order and document metadata, but
  exotic workbook features (charts, images, pivot caches, macros) are not part of
  the MVP and may not survive a round-trip.
- One Summary cell in the reference sample has source bytes that cannot be
  recovered; it is intentionally left unchanged rather than risk corruption.
- The Windows build is produced and verified by CI; it has not been executed on a
  Windows machine from this Linux development environment.
