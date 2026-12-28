# Auggie

Auggie is my lab assistant. You say what kind of damage you want (`.typo()`, `.homophone()`, `.redact()`) and Auggie goes and finds the right glitchling, so you don't have to memorize everybody's name and signature.

- **Scope**: runs the show. Builds a whole [`Gaggle`](../index.md#the-gaggle), and is one.
- **Signature**: `Auggie(glitchlings=None, *, seed=151)`.
- **Behavior**: every helper adds a glitchling to the roster and hands back the same Auggie, so you can keep chaining.

## Quick start

```python
from glitchlings import Auggie, SAMPLE_TEXT

auggie = (
    Auggie(seed=404)
    .typo(rate=0.015)
    .confusable(rate=0.01, classes=["LATIN", "CYRILLIC"])
    .homophone(rate=0.02)
)

print(auggie(SAMPLE_TEXT)[:240])
```

When you're done adding, call Auggie on your text the way you would any other `Gaggle`. The glitchlings still sort themselves into [attack waves](../index.md#the-gaggle), whatever order you added them in.

## The helpers

| Ask for | You get |
|---------|---------|
| `.typo()` | [Typogre](typogre.md) |
| `.confusable()` | [Mim1c](mim1c.md) |
| `.homophone()` | [Wherewolf](wherewolf.md) |
| `.stretch()` | [Hokey](hokey.md) |
| `.remix()` | [Rushmore](rushmore.md) |
| `.redact()` | [Redactyl](redactyl.md) |
| `.ocr()` | [Scannequin](scannequin.md), including its [`pleias_print`](scannequin.md#low-resolution-print-with-pleias-ocr) and [`pleias_archive`](scannequin.md#historical-scans-with-pleias-ocr) profiles |
| `.zero_width()` | [Zeedub](zeedub.md) |
| `.pedantry()` | [Pedant](pedant.md), holding a Coeurite stone unless you say otherwise |
| `.curly_quotes()` | [Pedant](pedant.md) with the Curlite stone |
| `.synonym()` | [Jargoyle](jargoyle.md) with the synonym dictionary |
| `.drift()` | [Jargoyle](jargoyle.md) with whichever dictionary you want |
| `.recolor()` | [Jargoyle](jargoyle.md) with the color dictionary, on every color word it finds |

They take the main parameters of the glitchling behind them:

```python
from glitchlings import Auggie
from glitchlings.zoo.pedant import PedantStone

auggie = (
    Auggie()
    .typo(rate=0.01, keyboard="DVORAK")
    .stretch(rate=0.4, extension_max=7)
    .pedantry(stone=PedantStone.COEURITE)
    .remix(modes=["delete", "swap"], swap_rate=0.02)
    .redact(rate=0.05)
)
```

Some of the newer options (Typogre's `motor_weighting`, Mim1c's `mode`, Zeedub's `placement`, Scannequin's presets) don't have a helper argument yet. For those, make the glitchling yourself and hand it over:

```python
from glitchlings import Auggie, Mim1c, Zeedub

automaton = Auggie(
    [Mim1c(rate=0.03, mode="single_script"), Zeedub(rate=0.01)],
    seed=2024,
)
```

You can keep chaining helpers onto that one too.

## Making variations

Auggie works from copies, so you can build a base mix once and branch off of it:

```python
base = Auggie().typo(rate=0.01).homophone(rate=0.02)
variant = base.clone(seed=999).synonym(rate=0.03)
```

`base` doesn't change.

## Datasets

Since Auggie is a `Gaggle`, the dataset helpers all work:

```python
from datasets import load_dataset
from glitchlings import Auggie

dataset = load_dataset("ag_news")
auggie = Auggie(seed=151).typo(rate=0.02).ocr(rate=0.01)

corrupted = auggie.corrupt_dataset(dataset, columns=["text"])
```
