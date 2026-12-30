"""PyInstaller entry point.

Kept separate from ``app/main.py`` so the packaged executable has a plain script
to launch. Run the app from source with ``python run.py`` or ``python -m app.main``.
"""

from app.main import main

if __name__ == "__main__":
    raise SystemExit(main())
