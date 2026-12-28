# Glitchlings Field Guide

Welcome, brave soul. You've found the field manual for wrangling glitchlings, the mischievous little creatures that corrupt your text and keep your evaluations honest.

We'll start with summoning your first glitchling and work up to full-scale chaos with the `Gaggle`. If your models have been getting a little too comfortable with clean data, you've come to the right place.

## Installation

Install from PyPI:

```bash
pip install -U glitchlings
```

That's it. You're ready to make a mess.

### Optional Extras

Glitchlings has DLC. These are optional extras that let them loose in other people's libraries:

```bash
pip install 'glitchlings[hf]'        # Hugging Face datasets
pip install 'glitchlings[torch]'     # PyTorch DataLoader
pip install 'glitchlings[lightning]' # Lightning DataModule
pip install 'glitchlings[langchain]' # LangChain runnables
pip install 'glitchlings[prime]'     # Prime Intellect RL environments
pip install 'glitchlings[tinker]'    # Tinker SFT (Python 3.11+)
pip install 'glitchlings[garak]'     # NVIDIA garak buffs (Python 3.11+)
pip install 'glitchlings[gutenberg]' # Project Gutenberg
pip install 'glitchlings[all]'       # Development and CI dependencies
```

[Integrations & DLC](integrations.md) goes through them one at a time, plus NVIDIA NeMo DataDesigner, which works too but doesn't have an extra.

### Development Install

If you're working from a clone, install it in editable mode:

```bash
pip install -e .[dev]
```

You'll need a Rust toolchain for that. The [Development Guide](development.md) covers the setup, the tests and the Rust side.

## Quickstart

Glitchlings are callable. Summon one, call it on some text, and get worse text back:

```python
from glitchlings import Gaggle, SAMPLE_TEXT, Typogre, Mim1c, Rushmore

gaggle = Gaggle(
    [
        Rushmore(rate=0.02),              # word deletions
        Rushmore(modes="duplicate", duplicate_rate=0.005),
        Mim1c(rate=0.01),                 # unicode confusables
        Typogre(rate=0.02),               # keyboard typos
    ],
    seed=1234,
)

print(gaggle(SAMPLE_TEXT))
```

> Onee morninᶃ, when Gregor Samsa woke from troubleⅾ dreams, he found himself transformed in his bed into a horible ｖermin...

All glitchlings are **deterministic**. Give the gaggle a `seed` and you can reproduce the chaos: same seed, same input, same output. Every time.

!!! note "Short text, low rates"
    Some glitchlings round down. Rushmore won't delete anything if `rate` times the number of words comes to less than 1, and Mim1c does the same with characters. If nothing's happening, turn up the rate or give them more to chew on.

## Meet Auggie

Don't want to memorize signatures? Let my assistant Auggie handle it. Tell Auggie what kind of damage you want, one call at a time:

```python
from glitchlings import Auggie, SAMPLE_TEXT

auggie = (
    Auggie(seed=404)
    .typo(rate=0.015)
    .confusable(rate=0.01)
    .homophone(rate=0.02)
)

print(auggie(SAMPLE_TEXT))
```

Auggie knows all the glitchlings by what they do, so you don't have to know them by name. [Auggie's page](glitchlings/auggie.md) has the full list of helpers.

## Where to Go Next

**Just getting started?** Meet everybody in the [Bestiary](monster-manual.md), or see what they do to the same paragraph at four different rates in the [Visual Gallery](glitchling-gallery.md).

**Building a pipeline?**

- [Attack Helper](attack.md): corrupt, tokenize and score in one call
- [Pipeline Workflows](pipeline-workflows.md): Hugging Face datasets, PyTorch, LangChain and friends
- [Configuration Files](configuration.md): rosters in YAML, so you can version them

**Testing scanned documents?** [Scannequin](glitchlings/scannequin.md) makes the usual OCR mistakes. Use its `pleias_print` profile for low-resolution English text and codes, or [`pleias_archive`](glitchlings/scannequin.md#historical-scans-with-pleias-ocr) for historical documents.

**Can't reproduce a result?** The [Determinism Guide](determinism.md) covers how seeds work and the usual ways to break them.

**Prefer the terminal?** Everything the `glitchlings` command can do is in the [CLI Reference](cli.md).

## The Gaggle

A `Gaggle` is a group of glitchlings that act as one:

```python
from glitchlings import Gaggle, Typogre, Mim1c

gaggle = Gaggle([Typogre(rate=0.02), Mim1c(rate=0.01)], seed=404)
result = gaggle("Your text here")
```

**Seeds.** You only need the one. The Gaggle derives a separate seed for each glitchling from the master seed you give it.

**Order.** Every glitchling has a scope (document, paragraph, sentence, word or character) and an order within that scope. The Gaggle sorts them for you, biggest first, so whole words get dropped before anybody starts making typos.

**Shorthand.** You can build a gaggle from names, specs like `"Typogre(rate=0.05)"`, glitchlings you've already configured, or a mix:

```python
from glitchlings import summon
gaggle = summon(["typogre", Mim1c(rate=0.01)], seed=404)
```

## The Attack Helper

If you want to know how much damage you did, use `Attack`:

```python
from glitchlings import Typogre
from glitchlings.attack import Attack

attack = Attack([Typogre(rate=0.02)], seed=404)
result = attack.run("Your text here")

print(result.corrupted)
print(result.metrics["normalized_edit_distance"])
```

It tokenizes the clean text and the corrupted text, scores how far apart they are, and knows what to do with a chat transcript. The [Attack Helper](attack.md) page has the rest.

## Command Line Interface

If you'd rather not write any Python, the `glitchlings` command does most of this too:

```bash
# See who gets sent out by default
glitchlings --list

# Set Typogre on some text
glitchlings -g typogre "Your text here"

# Same thing, with parameters
glitchlings -g "Typogre(rate=0.05)" "Your text here"

# Corrupt a file and show the diff
glitchlings -g typogre --input-file document.txt --diff

# Pipe text through it
echo "Some text" | glitchlings -g mim1c

# Get metrics as JSON
glitchlings --attack --sample
```

The rest of the options are in the [CLI Reference](cli.md).

## Further Reading

- [Analysis Tools](analysis-tools.md): SeedSweep, GridSearch and the comparison helpers
- [Keyboard Layouts](keyboard-layouts.md): which keys are next to which, for Typogre
- [Development Guide](development.md): the tests, and how to work on the thing itself
