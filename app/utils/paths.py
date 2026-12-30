"""Output-path helpers.

The output is always placed next to the input file and never replaces it.
"""

from __future__ import annotations

from pathlib import Path

PROCESSED_SUFFIX = "_processed"


def build_output_path(input_path: str | Path) -> Path:
    """Return the output path for *input_path*.

    Uses ``<name>_processed<ext>`` in the same directory. If the input is
    itself already a processed file (or the generated name would collide with
    the input), the suffix is applied again so the original is never targeted.
    """
    source = Path(input_path)
    candidate = source.with_name(f"{source.stem}{PROCESSED_SUFFIX}{source.suffix}")

    if candidate.resolve() == source.resolve():
        candidate = source.with_name(
            f"{source.stem}{PROCESSED_SUFFIX}{PROCESSED_SUFFIX}{source.suffix}"
        )

    return candidate
