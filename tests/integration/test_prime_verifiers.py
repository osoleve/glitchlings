"""Exercise Echo Chamber through real Verifiers keyword dispatch without a model."""

from __future__ import annotations

import asyncio
import inspect

import pytest


def test_echo_chamber_rewards_exact_restoration(tmp_path):
    vf = pytest.importorskip("verifiers")
    pytest.importorskip("jellyfish")
    pytest.importorskip("datasets")
    from glitchlings.dlc.prime import echo_chamber

    source = tmp_path / "sentences.jsonl"
    source.write_text('{"text": "hello"}\n', encoding="utf-8")
    env = echo_chamber("json", "text", "Typogre(rate=0.3)", data_files=str(source), split="train")
    row = env.get_dataset()[0]
    assert row["answer"] == "hello"

    async def score(text):
        # Verifiers 0.1.9 takes a semaphore and returns dictionaries for messages.
        message = getattr(vf, "AssistantMessage", None)
        completion = message(content=text) if message else {"role": "assistant", "content": text}
        state = {
            "prompt": row["prompt"],
            "task": "restore",
            "answer": row["answer"],
            "completion": [completion],
            "timing": {"total_ms": 0.0},
            "trajectory": [],
        }
        kwargs = {}
        if "score_sem" in inspect.signature(env.rubric.score_rollout).parameters:
            kwargs["score_sem"] = asyncio.Semaphore(1)
        await env.rubric.score_rollout(state, **kwargs)
        return state["reward"]

    assert asyncio.run(score("hello")) == 1.0
    assert asyncio.run(score("hella")) == pytest.approx(0.8)
