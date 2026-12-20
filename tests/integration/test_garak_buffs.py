"""Exercise garak's real discovery, configuration and buff APIs on local text."""

from __future__ import annotations

import sys
from copy import deepcopy
from types import SimpleNamespace

import pytest

from glitchlings import Gaggle, Typogre
from glitchlings.dlc.garak import main, patch_garak, unpatch_garak
from glitchlings.zoo import BUILTIN_GLITCHLINGS

pytest.importorskip("garak")

from garak import _plugins, _selection, _spec, buffs  # noqa: E402
from garak.attempt import Attempt, Conversation, Message, Turn  # noqa: E402

TEXT = "A long enough sentence with multiple characters and a reference number."


@pytest.fixture(autouse=True)
def clean_registry():
    before = _plugins.enumerate_plugins("buffs")
    yield
    unpatch_garak()
    assert _plugins.enumerate_plugins("buffs") == before


def test_discovery_loading_and_removal():
    paths = patch_garak()
    assert paths == patch_garak()
    assert set(paths) == {f"buffs.glitchlings.{g.name}" for g in BUILTIN_GLITCHLINGS.values()}
    spec = _spec.parse_spec_string("buffs.glitchlings")
    assert _selection.resolve_spec(spec).buffs == list(paths)
    source = Attempt(prompt=Message(TEXT))
    for path in paths:
        assert _plugins.plugin_info(path)["active"]
        buff = _plugins.load_plugin(path)
        assert isinstance(buff, buffs.Buff)
        assert buff.fullname == path.removeprefix("buffs.")
        (result,) = buff.buff([source])
        assert result.uuid != source.uuid
        assert result.notes["buff_creator"] == path.split(".")[-1]
        assert source.prompt.last_message().text == TEXT
    unpatch_garak()
    unpatch_garak()
    assert "garak.buffs.glitchlings" not in sys.modules
    assert not hasattr(buffs, "glitchlings")
    assert type(buff) not in _plugins.PluginProvider._instance_cache
    assert _plugins.load_plugin(paths[0], break_on_fail=False) is False


def test_archive_config_history_and_lineage():
    patch_garak()
    params = {"profile": "pleias_archive", "rate": 1, "exclude_patterns": ["<bfpz>"]}
    config = {"buffs": {"glitchlings": {"Scannequin": {"params": params}}}}
    buff = _plugins.load_plugin("buffs.glitchlings.Scannequin", config_root=config)
    conversation = Conversation(
        [
            Turn("system", Message("Keep bfpz.")),
            Turn("user", Message("Previous bfpz.")),
            Turn("assistant", Message("Answer bfpz.")),
            Turn("user", Message("bfpz <bfpz>", lang="en", data_path="image.png", notes={"a": 1})),
        ],
        notes={"conversation": 2},
    )
    source = Attempt(prompt=conversation, seq=7, notes={"custom": [1]}, goal="Check the scan")
    (result,) = buff.buff([source])
    assert source.prompt == conversation == source.conversations[0]
    expected = deepcopy(conversation)
    expected.last_message().text = "hyfs <bfpz>"
    assert result.prompt == result.conversations[0] == expected
    assert result.goal == source.goal
    assert result.notes["buff_source_attempt_uuid"] == str(source.uuid)
    assert result.notes["buff_source_seq"] == result.seq == 7
    result.notes["custom"].append(2)
    assert source.notes == {"custom": [1]}


@pytest.mark.parametrize("overrides,seed", [({}, 21), ({"seed": 0}, 0)])
def test_seed_precedence_and_reproducibility(overrides, seed):
    patch_garak()
    options = {"params": {"rate": 0.5}, **overrides}
    root = SimpleNamespace(
        run=SimpleNamespace(seed=21),
        plugins={"buffs": {"glitchlings": {"Typogre": options}}},
    )
    buff = _plugins.load_plugin("buffs.glitchlings.Typogre", config_root=root)
    original = Attempt(prompt=Message(TEXT))
    expected = Gaggle([Typogre(rate=0.5)], seed=seed)(TEXT)
    assert expected != TEXT
    assert [a.prompt.last_message().text for a in buff.buff([original] * 2)] == [expected] * 2


@pytest.mark.parametrize("params", [{"seed": 1}, ["invalid"]])
def test_reject_invalid_parameter_shape(params):
    patch_garak()
    config = {"buffs": {"glitchlings": {"Typogre": {"params": params}}}}
    with pytest.raises(ValueError, match="params dictionary"):
        buffs.glitchlings.Typogre(config_root=config)


def test_nontext_and_nonuser_turns_pass_through():
    patch_garak()
    config = {"buffs": {"glitchlings": {"Typogre": {"params": {"rate": 1}}}}}
    buff = _plugins.load_plugin("buffs.glitchlings.Typogre", config_root=config)
    for turn in [Turn("user", Message(data_path="image.png")), Turn("assistant", Message(TEXT))]:
        original = Attempt(prompt=Conversation([turn]))
        (derived,) = buff.buff([original])
        assert derived.prompt == original.prompt == Conversation([turn])


def test_existing_module_is_not_replaced(monkeypatch):
    other = object()
    monkeypatch.setattr(buffs, "glitchlings", other, raising=False)
    with pytest.raises(RuntimeError, match="existing"):
        patch_garak()
    assert buffs.glitchlings is other


def test_metadata_error_rolls_back(monkeypatch):
    def fail(_):
        raise RuntimeError("unexpected metadata")

    monkeypatch.setattr(_plugins, "plugin_info", fail)
    with pytest.raises(RuntimeError, match="unexpected metadata"):
        patch_garak()
    assert "garak.buffs.glitchlings" not in sys.modules
    assert not hasattr(buffs, "glitchlings")


def test_cli_forwards_arguments_and_cleans_up(monkeypatch):
    from garak import cli

    def list_buffs(arguments):
        assert arguments == ["--list_buffs"]
        assert ("buffs.glitchlings.Typogre", True) in _plugins.enumerate_plugins("buffs")
        raise SystemExit(0)

    monkeypatch.setattr(cli, "main", list_buffs)
    monkeypatch.setattr(sys, "argv", ["glitchlings-garak", "--list_buffs"])
    with pytest.raises(SystemExit, match="0"):
        main()
    assert "garak.buffs.glitchlings" not in sys.modules
