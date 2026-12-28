# Analysis Tools

One [`Attack`](attack.md) tells you what happened once. These four tell you whether to believe it:

| Tool | What you're asking |
|------|---------------------|
| **SeedSweep** | "Did I just get a weird seed?" |
| **GridSearch** | "How far do I have to turn this up?" |
| **compare_tokenizers** | "Which tokenizer takes this the hardest?" |
| **compare_glitchlings** | "Who does the most damage?" |

## SeedSweep

Any one seed can be unusually kind or unusually mean. SeedSweep runs the same attack with a whole lot of them and gives you the mean, standard deviation, min, max and median, so you know what's typical and how much it moves around.

```python
from glitchlings import Typogre, SeedSweep

sweep = SeedSweep(Typogre(rate=0.05), tokenizer="cl100k_base")
result = sweep.run("Hello world", seeds=range(100))

print(result.summary())
```

### Reading the numbers

```python
print(result.aggregate_stats["normalized_edit_distance"])
# {"mean": 0.15, "std": 0.02, "min": 0.10, "max": 0.22, "median": 0.14}
```

A big `std` means the seed is doing a lot of the work, so don't report a result from a single one. If you need it to settle down, try a longer text or a higher rate. If `min` and `max` are far apart but `std` is small, you've got a few oddballs, and they're worth a look.

### Finding the oddballs

```python
# Seeds that did a lot of damage
high_impact = result.filter_by_metric(
    "normalized_edit_distance",
    min_value=0.2  # Only seeds with NED >= 0.2
)

for seed, attack_result in high_impact.items():
    print(f"Seed {seed}: {attack_result.corrupted}")
```

Use `max_value` to go the other way and find the seeds that barely touched it.

### Watching it go

```python
def on_progress(completed):
    print(f"Completed {len(completed)} / 1000 seeds")

result = sweep.run(
    text,
    seeds=range(1000),
    progress_callback=on_progress,
)
```

### Quitting early

If you only need one seed that does what you want, stop when you find it:

```python
result = sweep.run(
    text,
    seeds=range(10000),
    early_stop=lambda seed, result: result.metrics["normalized_edit_distance"] > 0.5,
)
print(f"Last seed tried: {result.seeds[-1]}")
```

---

## GridSearch

You could try `rate=0.01`, and then `rate=0.02`, and then lose track of which one you liked. GridSearch tries every combination you give it and ranks them by whichever metric you care about.

```python
from glitchlings import Typogre, GridSearch

grid = GridSearch(
    Typogre,
    param_grid={"rate": [0.01, 0.05, 0.1, 0.2]},
    tokenizer="cl100k_base",
)
result = grid.run("Hello world", rank_by="normalized_edit_distance", minimize=False)

print(result.summary())
print(f"Most damage at rate: {result.best_point.params['rate']}")
```

!!! warning "Which way is best?"
    `minimize` is `True` unless you say otherwise, so for edit distance the "best" point is the one that did the *least* damage. If you're looking for the most, pass `minimize=False`.

### More than one parameter

```python
grid = GridSearch(
    Typogre,
    param_grid={
        "rate": [0.01, 0.05, 0.1],
        "shift_slip_rate": [0.0, 0.05, 0.1],
        "motor_weighting": ["uniform", "wet_ink", "hastily_edited"],
    },
    tokenizer="cl100k_base",
)
result = grid.run(text, rank_by="normalized_edit_distance", minimize=False)
```

That's all 27 combinations (3 × 3 × 3). It gets out of hand fast: four parameters with ten values each is 10,000 runs, so start small.

### Digging through the results

```python
# Everything it tried
for point in result.points:
    print(f"{point.params} -> NED={point.metrics['normalized_edit_distance']:.4f}")

# Enough damage to notice, not so much you can't read it
good_configs = result.filter_by_metric(
    "normalized_edit_distance",
    min_value=0.1,
    max_value=0.3,
)

# Just the runs with a particular setting
low_rate_configs = result.filter_by_params(rate=0.01)
```

### Holding something still

Use `base_params` for the settings you aren't searching over:

```python
grid = GridSearch(
    Typogre,
    param_grid={"rate": [0.01, 0.05, 0.1]},
    base_params={"keyboard": "DVORAK"},  # Same for every combination
)
```

---

## compare_tokenizers

This one corrupts your text once, then runs the same result through as many tokenizers as you like.

```python
from glitchlings import Typogre, compare_tokenizers

result = compare_tokenizers(
    "Hello world",
    Typogre(rate=0.1),
    tokenizers=["cl100k_base", "o200k_base", "gpt2"],
    seed=42,
)

print(result.summary())
```

### Why bother?

Because the same typo isn't the same typo to everybody. Say you've got "Hé11o wör1d". One tokenizer might see this:

`["H", "é", "11", "o", " wör", "1", "d"]`

And another might see this:

`["H", "é", "1", "1", "o", " w", "ö", "r", "1", "d"]`

You can still read it just fine. But one model got seven tokens and the other got ten, they aren't the same tokens, and you're paying by the token.

### Looking closer

```python
# Metrics side by side
for metric, values in result.metric_comparison.items():
    print(f"{metric}:")
    for tokenizer, value in values.items():
        print(f"  {tokenizer}: {value:.4f}")

# How much longer did it get?
for entry in result.entries:
    input_count = len(entry.result.input_tokens)
    output_count = len(entry.tokens)
    print(f"{entry.tokenizer_name}: {input_count} -> {output_count} tokens")
```

If you're trying to find the tokenizer that holds up best, use a long text and look for the lowest edit distance:

```python
result = compare_tokenizers(
    long_text,
    Typogre(rate=0.05),
    tokenizers=["cl100k_base", "o200k_base", "gpt2"],
)

for entry in result.entries:
    ned = entry.metrics["normalized_edit_distance"]
    print(f"{entry.tokenizer_name}: NED={ned:.4f}")
```

---

## compare_glitchlings

The other way around: one text, one tokenizer, and as many glitchlings as you care to line up.

```python
from glitchlings import SAMPLE_TEXT, Typogre, Mim1c, Wherewolf, compare_glitchlings

result = compare_glitchlings(
    SAMPLE_TEXT,
    [
        ("typogre", Typogre(rate=0.05)),
        ("confusables", Mim1c(rate=0.05)),
        ("homophones", Wherewolf(rate=0.05)),
    ],
    tokenizer="o200k_base",
)

print(result.summary())
```

Give it something longer than "Hello world". At a rate of 0.05, Mim1c and Wherewolf will usually leave that alone.

### Picking a winner

```python
# Higher NED = more damage
ranked = result.rank_by("normalized_edit_distance", minimize=False)

print("Most disruptive:")
for entry in ranked[:3]:
    print(f"  {entry.name}: NED={entry.metrics['normalized_edit_distance']:.4f}")
```

### What to expect

Roughly, anyway. Your text and your tokenizer get a vote.

| Who | What tends to happen |
|-----------------|----------------|
| **Typogre** (typos) | Words break into fragments, so the token count goes up along with the edit distance |
| **Mim1c** (lookalikes) | Same idea, but worse for its size, since the replacement characters are rare |
| **Wherewolf** (homophones) | Usually one ordinary word traded for another, so it depends on how your tokenizer splits them |
| **Rushmore** (dropped and swapped words) | The tokens are mostly still good, but some are missing or out of order, so retention drops |

You can also line up one glitchling against itself:

```python
result = compare_glitchlings(
    text,
    [
        ("char_typos", Typogre(rate=0.05)),
        ("word_drop", Rushmore(modes="delete", rate=0.05)),
        ("word_dup", Rushmore(modes="duplicate", rate=0.05)),
        ("word_swap", Rushmore(modes="swap", rate=0.05)),
    ],
    tokenizer="cl100k_base",
)
```

---

## Getting the numbers out

### CSV

```python
sweep_result.export_csv("sweep_results.csv")
grid_result.export_csv("grid_results.csv", include_params=True)
comparison_result.export_csv("comparison.csv")
```

### pandas

You'll need to `pip install pandas` yourself.

```python
# SeedSweep: one row per seed, one column per metric
df = sweep_result.to_dataframe()
df.describe()

# GridSearch: a column for each parameter and each metric
df = grid_result.to_dataframe()
df.sort_values("normalized_edit_distance")

# Comparisons: one row per tokenizer or glitchling
df = comparison_result.to_dataframe()
df.plot(kind="bar")
```

### JSON

Everything has a `to_report()`:

```python
import json

report = result.to_report()
print(json.dumps(report, indent=2))
```

---

## All four together

Here's one way to use the whole set, starting from "I don't know who to use" and ending with a number you can defend:

```python
from glitchlings import (
    Typogre, Mim1c, Wherewolf,
    SeedSweep, GridSearch,
    compare_glitchlings, compare_tokenizers,
)

text = "The quick brown fox jumps over the lazy dog."

# Step 1: Who does the most damage?
glitch_comparison = compare_glitchlings(
    text,
    [
        ("typogre", Typogre(rate=0.1)),
        ("mim1c", Mim1c(rate=0.1)),
        ("wherewolf", Wherewolf(rate=0.1)),
    ],
    tokenizer="cl100k_base",
)
worst = glitch_comparison.rank_by("normalized_edit_distance", minimize=False)[0]
print(f"Most damage: {worst.name}")

# Step 2: How far do we turn it up? (Say it was Typogre)
grid = GridSearch(
    Typogre,
    param_grid={"rate": [0.01, 0.02, 0.05, 0.1, 0.15, 0.2]},
)
grid_result = grid.run(text, rank_by="normalized_edit_distance", minimize=False)
best_rate = grid_result.best_point.params["rate"]
print(f"Best rate: {best_rate}")

# Step 3: Was that a fluke?
sweep = SeedSweep(Typogre(rate=best_rate))
sweep_result = sweep.run(text, seeds=range(100))
print(f"NED: {sweep_result.aggregate_stats['normalized_edit_distance']}")

# Step 4: Does it depend on the tokenizer?
tokenizer_comparison = compare_tokenizers(
    text,
    Typogre(rate=best_rate),
    tokenizers=["cl100k_base", "o200k_base", "gpt2"],
)
print(tokenizer_comparison.summary())
```

## Before you run a big one

- **SeedSweep** keeps every result in memory, tokens and all. For a really big sweep, split the seeds into batches and hang on to each batch's `per_seed_metrics`.
- **GridSearch** runs one combination at a time, and there are always more combinations than you think.
- **compare_tokenizers** is cheap, since it only corrupts the text once. **compare_glitchlings** corrupts it again for everybody on the list.

For the full signatures, ask Python:

```python
from glitchlings import SeedSweep, GridSearch
help(SeedSweep)
help(GridSearch.run)
```
