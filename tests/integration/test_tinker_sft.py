"""Check real Tinker loss masks with the tokenizer bundled in tml-renderers."""

from __future__ import annotations

import pytest

from glitchlings import Typogre
from glitchlings.dlc.tinker import glitched_datums


def test_tinker_supervised_targets_and_token_budget():
    tinker = pytest.importorskip("tinker")
    pytest.importorskip("tinker_cookbook")
    from tinker_cookbook import model_info, renderers
    from tinker_cookbook.supervised.data import conversation_to_datums
    from tinker_cookbook.tokenizer_utils import get_tokenizer

    model = "thinkingmachines/Inkling-2-Mini"
    renderer = renderers.get_renderer(
        model_info.get_recommended_renderer_name(model), get_tokenizer(model)
    )
    messages = [
        {"role": "user", "content": "Wherever you go, there you are."},
        {"role": "assistant", "content": "Wherever you go, there you are."},
    ]
    (clean,) = conversation_to_datums(
        messages,
        renderer,
        max_length=None,
        train_on_what=renderers.TrainOnWhat.LAST_ASSISTANT_MESSAGE,
    )

    def render(limit):
        (datum,) = glitched_datums(messages, Typogre(rate=0.2), renderer=renderer, max_length=limit)
        return datum

    def weighted_targets(datum):
        inputs = datum.loss_fn_inputs
        assert datum.model_input.length == len(inputs["target_tokens"].data)
        pairs = zip(inputs["target_tokens"].data, inputs["weights"].data, strict=True)
        return [(token, weight) for token, weight in pairs if weight > 0]

    noisy = render(4096)
    assert isinstance(noisy, tinker.Datum)
    assert noisy.model_input.to_ints() != clean.model_input.to_ints()
    assert weighted_targets(noisy) == weighted_targets(clean)
    assert render(noisy.model_input.length + 1).model_input.to_ints() == noisy.model_input.to_ints()
    with pytest.raises(ValueError, match="exceeding max_length"):
        render(noisy.model_input.length)
