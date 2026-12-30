"""User-selected processing options and the result of a processing run."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class ProcessingOptions:
    """Which operations the user asked for."""

    fix_summary: bool = False
    remove_columns: bool = False

    def any_selected(self) -> bool:
        return self.fix_summary or self.remove_columns


@dataclass
class ProcessingResult:
    """Outcome of a successful processing run."""

    input_path: Path
    output_path: Path
    applied: list[str] = field(default_factory=list)
    fixed_cells: int = 0
    removed_columns: int = 0
    notes: list[str] = field(default_factory=list)

    def summary_text(self) -> str:
        """Human-readable, single-paragraph summary for the UI."""
        parts: list[str] = [f"Processed: {', '.join(self.applied)}"]
        if self.fixed_cells:
            parts.append(f"{self.fixed_cells} Summary cell(s) fixed")
        if self.removed_columns:
            parts.append(f"{self.removed_columns} column(s) removed")
        parts.extend(self.notes)
        return "; ".join(parts)
