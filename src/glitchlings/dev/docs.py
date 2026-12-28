"""Developer helpers for refreshing generated documentation assets."""

from __future__ import annotations

import runpy
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
DOCS_DIR = REPO_ROOT / "docs"


def refresh_cli_reference() -> None:
    """Regenerate only the CLI reference."""
    path = DOCS_DIR / "build_cli_reference.py"
    if not path.is_file():
        raise FileNotFoundError(f"Documentation helper not found: {path}")
    runpy.run_path(str(path), run_name="__main__")
    print("Refreshed docs/cli.md")


def refresh_monster_manual() -> None:
    """Preserve the hand-edited Monster Manual."""
    print("Skipped docs/monster-manual.md (hand-edited)")


def refresh_gallery() -> None:
    """Preserve the hand-edited gallery."""
    print("Skipped docs/glitchling-gallery.md (hand-edited)")


def refresh_all() -> None:
    """Refresh generated documentation and report protected pages."""
    refresh_cli_reference()
    refresh_monster_manual()
    refresh_gallery()


def main() -> None:
    refresh_all()


if __name__ == "__main__":
    main()
