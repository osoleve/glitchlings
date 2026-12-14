"""Prepare supervised Tinker examples locally from text conversations."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, Literal

from ..compat.loaders import tinker_data
from ..util.adapters import coerce_gaggle
from ..util.transcripts import Transcript
from ..zoo import Gaggle, Glitchling

if TYPE_CHECKING:
    from tinker import Datum
    from tinker_cookbook.renderers import Renderer

__all__ = ["glitched_datums"]


def _text_conversation(messages: Sequence[Mapping[str, Any]]) -> Transcript:
    """Require text turns so that neither prompts nor targets are silently skipped."""
    turns: Transcript = []
    for index, message in enumerate(messages):
        if not isinstance(message, Mapping) or message.get("role") not in (
            "system",
            "user",
            "assistant",
        ):
            raise ValueError(f"Expected a system, user or assistant message at index {index}")
        if not isinstance(message.get("content"), str):
            raise TypeError(f"Message {index} must have string content")
        turns.append(dict(message))

    if not any(turn["role"] == "user" for turn in turns):
        raise ValueError("Expected at least one user message")
    if turns[-1]["role"] != "assistant" or not turns[-1]["content"].strip():
        raise ValueError("Expected a non-empty final assistant message")
    return turns


def glitched_datums(
    messages: Sequence[Mapping[str, Any]],
    glitchlings: Glitchling | Gaggle | str | Iterable[str | Glitchling],
    *,
    renderer: Renderer,
    max_length: int,
    seed: int | None = None,
    train_on_what: Literal["last_assistant_message", "all_assistant_messages"] = (
        "last_assistant_message"
    ),
) -> list[Datum]:
    """Corrupt user turns and render one conversation into Tinker SFT datums.

    Supply a text chat ending in an assistant answer and the model's Cookbook
    renderer. Only the last answer receives loss by default. Use
    ``train_on_what="all_assistant_messages"`` to supervise every answer.

    New gaggles default to seed 151. An existing gaggle keeps its seed unless
    overridden. The caller's gaggle and messages are left untouched.

    ``max_length`` counts tokens before the next-token shift. Raise ValueError
    if any example would be truncated or has no supervised tokens. Use this
    function inside a Cookbook dataset's ``flatmap_fn`` to keep all examples.
    """
    if not isinstance(max_length, int) or max_length < 2:
        raise ValueError("max_length must be an integer of at least 2 tokens")
    if train_on_what not in ("last_assistant_message", "all_assistant_messages"):
        raise ValueError("train_on_what must be last_assistant_message or all_assistant_messages")
    turns = _text_conversation(messages)
    data = tinker_data.require("Tinker SFT requires Python 3.11+ and glitchlings[tinker]")

    if isinstance(glitchlings, Gaggle):
        glitchlings = glitchlings.clone(seed=seed)
    gaggle = coerce_gaggle(
        glitchlings, seed=151 if seed is None else seed, transcript_target="user"
    )
    # The Cookbook truncates from the end. Render first so we never trim the answer.
    datums: list[Datum] = data.conversation_to_datums(
        gaggle.corrupt(turns),
        renderer,
        max_length=None,
        train_on_what=data.TrainOnWhat(train_on_what),
    )
    if not datums:
        raise ValueError("The renderer produced no supervised examples")
    for datum in datums:
        length = datum.model_input.length + 1
        if length > max_length:
            raise ValueError(
                f"Rendered example has {length} tokens, exceeding max_length={max_length}"
            )
        if not any(weight > 0 for weight in datum.loss_fn_inputs["weights"].data):
            raise ValueError("Rendered example has no supervised tokens")
    return datums
