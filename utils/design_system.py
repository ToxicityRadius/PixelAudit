"""Atlas design-system reference loading."""

from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def load_atlas_reference():
    """Load the checked-in Atlas reference relative to the project root."""
    path = Path(__file__).resolve().parent.parent / "atlas_design_system.md"
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        return f"Atlas reference unavailable: {exc}"
