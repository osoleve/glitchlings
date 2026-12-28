"""Regression tests for the developer documentation commands."""

import runpy
import shutil
from pathlib import Path

import pytest

from glitchlings.dev import docs


def test_refresh_entry_points(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Exercise the console target and the module guard on a disposable source tree."""
    root = tmp_path / "docs"
    root.mkdir()
    module = tmp_path / "src/glitchlings/dev/docs.py"
    module.parent.mkdir(parents=True)
    shutil.copyfile(docs.__file__, module)
    builder = Path(__file__).resolve().parents[2] / "docs" / "build_cli_reference.py"
    shutil.copyfile(builder, root / builder.name)
    cli = root / "cli.md"
    protected = [root / "monster-manual.md", root / "glitchling-gallery.md"]
    for page in protected:
        page.write_bytes(b"hand-edited\r\n")
    for name in ("build_monster_manual.py", "build_glitchling_gallery.py"):
        (root / name).write_text("raise AssertionError('unsafe builder')", encoding="utf-8")

    api = runpy.run_path(str(module))
    cli.write_bytes(b"stale")
    api["main"]()
    generated = cli.read_bytes()
    assert b"glitchlings --list" in generated
    assert "Refreshed docs/cli.md" in capsys.readouterr().out
    cli.write_bytes(b"stale again")
    runpy.run_path(str(module), run_name="__main__")
    assert cli.read_bytes() == generated
    api["refresh_all"]()
    assert cli.read_bytes() == generated
    output = capsys.readouterr().out
    api["refresh_monster_manual"]()
    api["refresh_gallery"]()
    for page in protected:
        assert page.read_bytes() == b"hand-edited\r\n"
        assert f"Skipped docs/{page.name}" in output


def test_refresh_propagates_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Make missing or failing generators visible to the caller."""
    monkeypatch.setattr(docs, "DOCS_DIR", tmp_path)
    with pytest.raises(FileNotFoundError):
        docs.main()
    (tmp_path / "build_cli_reference.py").write_text(
        "raise RuntimeError('builder failed')",
        encoding="utf-8",
    )
    with pytest.raises(RuntimeError, match="builder failed"):
        docs.main()
