"""Prepare a Tinker cleanup batch locally with Python 3.11+ and glitchlings[tinker]."""

from datasets import Dataset
from tinker_cookbook import model_info, renderers
from tinker_cookbook.supervised.data import SupervisedDatasetFromHFDataset
from tinker_cookbook.tokenizer_utils import get_tokenizer

from glitchlings import Gaggle, Typogre
from glitchlings.dlc.tinker import glitched_datums


def main() -> None:
    """Render two noisy prompts and show the clean targets without starting a training run."""
    model = "thinkingmachines/Inkling-2-Mini"
    tokenizer = get_tokenizer(model)
    renderer = renderers.get_renderer(model_info.get_recommended_renderer_name(model), tokenizer)
    noise = Gaggle([Typogre(rate=0.08)], seed=404, exclude_patterns=[r"REF-\d+"])
    rows = Dataset.from_dict(
        {"text": ["Please check REF-4821 before closing.", "The train arrives on Friday."]}
    )

    def to_datums(row):
        messages = [
            {"role": "system", "content": "Correct the spelling. Return only the sentence."},
            {"role": "user", "content": row["text"]},
            {"role": "assistant", "content": row["text"]},
        ]
        return glitched_datums(messages, noise, renderer=renderer, max_length=4096)

    dataset = SupervisedDatasetFromHFDataset(rows, batch_size=2, flatmap_fn=to_datums)
    for datum in dataset.get_batch(0):
        targets = datum.loss_fn_inputs["target_tokens"].data
        weights = datum.loss_fn_inputs["weights"].data
        answer = [t for t, w in zip(targets, weights, strict=True) if w > 0]
        print("Rendered input", tokenizer.decode(datum.model_input.to_ints()))
        print("Supervised tokens", tokenizer.decode(answer))


if __name__ == "__main__":
    main()
