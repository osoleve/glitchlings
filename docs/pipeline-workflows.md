# Pipeline workflows

You've already got a pipeline, and you'd rather not rewrite it just to make the text worse. This page walks through the libraries the glitchlings know how to climb into. If you only want the list of extras, that's [Integrations & DLC](integrations.md).

The routine is the same everywhere: tell them which columns hold text, give them a seed, and they'll do the rest.

## Hugging Face Datasets

There are two ways in: call the gaggle's own method, or wrap the dataset.

### The gaggle's method

```python
from datasets import load_dataset
from glitchlings import Gaggle, Typogre, Mim1c

dataset = load_dataset("ag_news", split="train")
gaggle = Gaggle([Typogre(rate=0.02), Mim1c(rate=0.01)], seed=404)

corrupted = gaggle.corrupt_dataset(dataset, columns=["text"])
```

You have to pass `columns`. Nobody wants to find out three days into a run that Typogre got into the labels.

### The wrapper

If you'd rather have something that looks like a dataset from the start:

```python
from datasets import load_dataset
from glitchlings.dlc.huggingface import GlitchedDataset

dataset = load_dataset("ag_news", split="train")
corrupted = GlitchedDataset(dataset, "typogre", column="text", seed=404)

# Use it like any other HF dataset
for example in corrupted:
    print(example["text"])  # Corrupted
```

### Worth knowing

**When the damage happens.** With the built-in glitchlings, both routes go through `dataset.map(..., batched=True)`. On a regular dataset that means the whole thing gets corrupted up front, so expect the wait there. A streaming dataset is corrupted as you read it.

**Saving it.** The result is a normal dataset, so the usual methods work:

```python
corrupted.save_to_disk("corrupted_ag_news/")
# or
corrupted.push_to_hub("yourname/corrupted-ag-news")
```

**Getting it back.** The same roster, seed and text give you the same corruption on any machine. Each row is corrupted on its own, so shuffling the rows or changing the batch size won't change what happens to them.

## PyTorch DataLoader

Wrap the loader you already have and it corrupts each batch on the way out:

```python
from torch.utils.data import DataLoader
from glitchlings.dlc.pytorch import GlitchedDataLoader
from glitchlings import Typogre

# Your existing loader
loader = DataLoader(dataset, batch_size=32, shuffle=True)

# Wrap it
noisy_loader = GlitchedDataLoader(
    loader,
    Typogre(rate=0.02),
    columns=["text"],
    seed=404
)

# Use it as normal
for batch in noisy_loader:
    # batch["text"] is corrupted
    # the other fields are untouched
    pass
```

One catch if you're training for several epochs: the same text gets the same typos every time through. If you want fresh ones each epoch, build a new wrapper with a new seed.

### Letting it guess the columns

Leave out `columns` and the wrapper looks at the first batch, then corrupts anything that looks like text (strings or lists of strings). That's handy right up until your batch has two text fields and one of them is the answer key.

```python
# Only corrupt the "question" field
noisy = GlitchedDataLoader(loader, typo, columns=["question"])

# Let it guess (risky if you have more than one text field)
noisy = GlitchedDataLoader(loader, typo)
```

## LangChain runnables

Wrap an LCEL chain to corrupt what goes in, what comes out, or both. The chain itself never finds out.

```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from glitchlings import Typogre
from glitchlings.dlc.langchain import GlitchedRunnable

# Build your chain as usual
prompt = ChatPromptTemplate.from_template("Answer: {question}")
chain = prompt | ChatOpenAI()

# Wrap it
glitched = GlitchedRunnable(
    chain,
    Typogre(rate=0.02),
    glitch_output=True,  # Also corrupt the response
    seed=404
)

response = glitched.invoke({"question": "What is the capital of France?"})
# Typogre got a turn at the question and the answer
```

### Picking the fields

```python
# Only corrupt the question field on the way in
glitched = GlitchedRunnable(chain, typo, input_columns=["question"])

# Name the field to corrupt on the way out (this needs glitch_output=True)
glitched = GlitchedRunnable(chain, typo, output_columns=["content"], glitch_output=True)
```

If you don't name them, the fields are worked out from the first payload. Naming `output_columns` doesn't switch the input side off.

## Tinker SFT

Use Python 3.11+ and `pip install 'glitchlings[tinker]'`. To see what comes out
before you spend anything, run `python examples/tinker_sft.py` from the checkout.
It builds a small cleanup batch locally, no API key needed, and pairs each noisy
sentence with its original.

For an existing Hugging Face dataset named `train_rows`, put the clean chat in a
`messages` column. The messages have to be text-only system, user and assistant
turns, with at least one user turn and an assistant answer at the end. Split your
training and evaluation rows before adding noise, or two variants of the same
source will end up on both sides.

```python
from tinker_cookbook import model_info, renderers
from tinker_cookbook.supervised.data import SupervisedDatasetFromHFDataset
from tinker_cookbook.tokenizer_utils import get_tokenizer

from glitchlings.dlc.tinker import glitched_datums

model = "thinkingmachines/Inkling-2-Mini"
renderer = renderers.get_renderer(
    model_info.get_recommended_renderer_name(model), get_tokenizer(model)
)

def to_datums(row):
    return glitched_datums(
        row["messages"], "Typogre(rate=0.02)", renderer=renderer,
        max_length=4096, seed=404,
    )

train_dataset = SupervisedDatasetFromHFDataset(
    train_rows, batch_size=8, flatmap_fn=to_datums
)
```

The Cookbook can make several examples out of one conversation, which is why this
uses `flatmap_fn`. Pick a batch size that fits your data, since this builder only
uses complete batches.

- **Inputs.** Every user turn is fair game. Pass a configured `Gaggle` if you need
  to protect spans with `exclude_patterns`. The helper clones it, keeps its seed
  unless you override it, and targets user turns even if the original targets the
  last message. Anything else you pass defaults to seed 151.
- **Loss.** Only the last assistant answer receives loss by default. Set
  `train_on_what="all_assistant_messages"` to supervise every answer.
- **Length.** `max_length` covers the full rendered sequence before the next-token
  shift, and noise can add tokens. If a sequence runs over, the helper raises
  `ValueError` instead of quietly eating the end of the answer. Run `to_datums`
  over your rows before training to find the oversized ones early.

Preparing the examples makes no training requests. The
[Cookbook training loop](https://tinker-docs.thinkingmachines.ai/cookbook/supervised-learning/)
takes it from there: clients, optimization and checkpoints.

## Prime Intellect environments

For RL experiments in the Prime ecosystem:

```python
from glitchlings import Mim1c, Typogre
from glitchlings.dlc.prime import load_environment

env = load_environment(
    "osoleve/syllabify-en",
    glitchlings=[Mim1c(rate=0.01), Typogre(rate=0.02)],
    seed=404,
    columns=["prompt"],
)
```

`load_environment` wraps the function of the same name in `verifiers` and lets the glitchlings loose on the environment's text fields. You can hand it a slug or an environment you've already built, and the glitchlings can be names, instances or a mix.

## Before a big run

**Try it on ten rows.** Read them. A rate that sounds modest can look alarming on the page, and it's much nicer to learn that before you corrupt a million examples.

**Write down the seed.** Keep it with the rest of the experiment's metadata, along with the roster, the rates and the glitchlings version. Without those, that dataset is a one-off.

## Install commands

```bash
pip install 'glitchlings[hf]'        # Hugging Face datasets
pip install 'glitchlings[torch]'     # PyTorch DataLoader
pip install 'glitchlings[langchain]' # LangChain runnables
pip install 'glitchlings[prime]'     # Prime Intellect
pip install 'glitchlings[tinker]'    # Tinker SFT (Python 3.11+)
pip install 'glitchlings[garak]'     # NVIDIA garak buffs (Python 3.11+)
pip install 'glitchlings[all]'       # Development and CI dependencies
```

## See also

- [Integrations & DLC](integrations.md): every optional extra
- [Determinism guide](determinism.md): seeds, and what they do and don't promise
- [Configuration files](configuration.md): keeping a roster in YAML
