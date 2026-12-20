"""The garak DLC must stay usable as an optional entry point."""

from __future__ import annotations

import pytest

from glitchlings.compat.loaders import OptionalDependency
from glitchlings.dlc import garak


def test_missing_garak_has_an_install_hint(monkeypatch):
    monkeypatch.setattr(garak, "garak_buffs", OptionalDependency("missing_garak_dependency"))
    with pytest.raises(ModuleNotFoundError, match=r"glitchlings\[garak\]"):
        garak.patch_garak()
    with pytest.raises(SystemExit, match=r"glitchlings\[garak\]"):
        garak.main()
    garak.unpatch_garak()
