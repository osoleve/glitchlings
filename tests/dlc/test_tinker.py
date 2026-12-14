"""Offline checks of the Tinker adapter, also run without the Tinker extra."""

from __future__ import annotations

from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from glitchlings import Gaggle, Typogre
from glitchlings.compat.loaders import OptionalDependency
from glitchlings.dlc import tinker

CHAT = [
    {"role": "system", "content": "Correct the spelling."},
    {"role": "user", "content": "Please check REF-4821 before the office closes."},
    {"role": "assistant", "content": "First answer."},
    {"role": "user", "content": "The cat is sleeping on the windowsill.", "name": "Sam"},
    {"role": "assistant", "content": "Final answer."},
]


def datum(length, weights=(0.0, 1.0)):
    return SimpleNamespace(
        model_input=SimpleNamespace(length=length),
        loss_fn_inputs={"weights": SimpleNamespace(data=weights)},
    )


@pytest.fixture
def convert(monkeypatch):
    convert = Mock(return_value=[datum(2), datum(4)])
    data = SimpleNamespace(TrainOnWhat=str, conversation_to_datums=convert)
    monkeypatch.setattr(tinker.tinker_data, "require", lambda message: data)
    return convert


def test_targets_only_users_and_keeps_all_datums(convert):
    messages = deepcopy(CHAT)
    renderer = object()
    gaggle = Gaggle(
        [Typogre(rate=0.4)], seed=404, transcript_target="assistant", exclude_patterns=[r"REF-\d+"]
    )
    result = tinker.glitched_datums(messages, gaggle, renderer=renderer, max_length=5)
    assert result == convert.return_value
    noisy, actual_renderer = convert.call_args.args
    assert actual_renderer is renderer
    assert convert.call_args.kwargs == {
        "max_length": None,
        "train_on_what": "last_assistant_message",
    }
    assert noisy[::2] == CHAT[::2]
    assert all(noisy[i]["content"] != CHAT[i]["content"] for i in (1, 3))
    assert "REF-4821" in noisy[1]["content"]
    assert noisy[3]["name"] == "Sam"
    expected = gaggle.clone()
    expected.transcript_target = "user"
    assert noisy == expected.corrupt(CHAT)
    assert messages == CHAT
    assert (gaggle.seed, gaggle.transcript_target) == (404, "assistant")


def test_seed_override_and_multiple_answers(convert):
    gaggle = Gaggle([Typogre(rate=0.3)], seed=42)
    for spec in (gaggle, "Typogre(rate=0.3)", [Typogre(rate=0.3)]):
        tinker.glitched_datums(
            CHAT,
            spec,
            renderer=object(),
            max_length=5,
            seed=0,
            train_on_what="all_assistant_messages",
        )
    assert gaggle.seed == 42
    assert all(call.args[0] == convert.call_args.args[0] for call in convert.call_args_list)
    assert convert.call_args.kwargs["train_on_what"] == "all_assistant_messages"


@pytest.mark.parametrize(
    ("messages", "error", "reason"),
    [
        ([], ValueError, "user"),
        ([CHAT[-1]], ValueError, "user"),
        (CHAT[:-1], ValueError, "final assistant"),
        ([CHAT[1], {"role": "assistant", "content": " "}], ValueError, "final assistant"),
        ([{"role": "tool", "content": "x"}], ValueError, "index 0"),
        ([{"role": "user", "content": []}, CHAT[-1]], TypeError, "string content"),
    ],
)
def test_rejects_unsupported_conversations(messages, error, reason, convert):
    with pytest.raises(error, match=reason):
        tinker.glitched_datums(messages, "typogre", renderer=object(), max_length=5)
    convert.assert_not_called()


def test_rejects_unsafe_settings(convert):
    with pytest.raises(ValueError, match="max_length"):
        tinker.glitched_datums(CHAT, "typogre", renderer=object(), max_length=0)
    with pytest.raises(ValueError, match="train_on_what"):
        tinker.glitched_datums(
            CHAT, "typogre", renderer=object(), max_length=5, train_on_what="all_tokens"
        )
    convert.assert_not_called()


@pytest.mark.parametrize(
    ("datums", "reason"),
    [
        ([], "no supervised examples"),
        ([datum(2), datum(5)], "6 tokens, exceeding max_length=5"),
        ([datum(2), datum(2, (0.0, 0.0))], "no supervised tokens"),
    ],
)
def test_rejects_bad_examples_anywhere_in_result(convert, datums, reason):
    convert.return_value = datums
    with pytest.raises(ValueError, match=reason):
        tinker.glitched_datums(CHAT, "typogre", renderer=object(), max_length=5)


def test_missing_extra(monkeypatch):
    monkeypatch.setattr(tinker, "tinker_data", OptionalDependency("missing_tinker_for_test"))
    with pytest.raises(ModuleNotFoundError, match=r"glitchlings\[tinker\]"):
        tinker.glitched_datums(CHAT, "typogre", renderer=object(), max_length=5)
