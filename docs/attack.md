# Attack Helper

`Attack` corrupts your text, tokenizes the before and the after, and tells you how far apart they are. One call, and you get the original, the corrupted version, both sets of tokens and token IDs, and the metrics, all in one object.

You could wire that up yourself with a `Gaggle` and a tokenizer. This saves you the trouble, and it handles seeds, batches and chat transcripts too.

```python linenums="1"
from glitchlings import Mim1c, Rushmore, Typogre
from glitchlings.attack import Attack

attack = Attack(
    [Rushmore(rate=0.2), Mim1c(rate=0.04), Typogre(rate=0.03)],
    seed=404,
)

result = attack.run("Glitchlings keep your evaluations honest.")
print(result.metrics["normalized_edit_distance"])
print(result.input_tokens)
print(result.output_tokens)
```

If you'd rather read it than parse it, use `summary()`. It shows the token counts, the metrics, and the first few tokens side by side:

```python linenums="1"
print(result.summary(max_rows=6))
```

## Parameters

- `glitchlings`: a `Glitchling`, a `Gaggle`, a spec like `"Typogre(rate=0.02)"`, or a list of glitchlings and specs. Lists get wrapped in a `Gaggle`.
- `seed`: the master seed (151 if you don't set one). If you pass in a `Gaggle` or `Glitchling` you already made, Attack reseeds a copy and leaves yours alone.
- `transcript_target`: which turns of a transcript to corrupt. More on that below.
- `tokenizer`: a name or an object. If you don't pick one, you get tiktoken's `o200k_base`, or a plain whitespace splitter if tiktoken isn't installed. More on that below, too.
- `metrics`: a dict of metric names and functions. You get all five [built-in metrics](#built-in-metric-reference) by default.

## Transcripts

Pass in a chat transcript (a list of dicts with `content` in them) and Attack treats each turn as its own sample. Every turn gets tokenized separately, and every metric comes back as a list with one number per turn, in order. An empty transcript gets you empty lists.

### Picking which turns to corrupt

That's what `transcript_target` is for:

| Value | Effect |
|-------|--------|
| `"last"` | Just the last turn (the default) |
| `"all"` | Everybody |
| `"assistant"` | Turns with `role="assistant"` |
| `"user"` | Turns with `role="user"` |
| `int` | One turn, by index (negative numbers count from the end) |
| `Sequence[int]` | Several turns, by index |

You can set it on an `Attack`, a `Gaggle` or a single `Glitchling`.

```python linenums="1"
from glitchlings import Typogre, Gaggle
from glitchlings.attack import Attack

# Corrupt only assistant turns
attack = Attack([Typogre()], transcript_target="assistant")

# Or set it directly on a Gaggle
gaggle = Gaggle([Typogre()], transcript_target="all")
```

## Batches of strings

A plain `list[str]` works too. Each string gets corrupted, tokenized and scored on its own, and the metrics come back as lists:

```python linenums="1"
attack = Attack(["Typogre(rate=0.02)"])
batched = attack.run(["left", "right"])
print(batched.metrics["normalized_edit_distance"])  # -> [0.0, 0.21]
```

## Comparing tokenizers

`compare_tokenizers()` corrupts your text once and shows the result to every tokenizer on the list:

```python linenums="1"
from glitchlings import Typogre, compare_tokenizers

result = compare_tokenizers(
    "Hello world",
    Typogre(rate=0.1),
    tokenizers=["cl100k_base", "o200k_base", "gpt2"],
    seed=42,
)

print(result.summary())
```


## Comparing glitchlings

`compare_glitchlings()` goes the other way. It holds the tokenizer still so you can find out who does the most damage to it:

```python linenums="1"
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

# Who did the most damage?
best = result.rank_by("normalized_edit_distance", minimize=False)[0]
print(f"Most disruptive: {best.name}")
```

## MetricName enum

If you don't want to type `"normalized_edit_distance"` over and over (and get it wrong once), there's an enum:

```python linenums="1"
from glitchlings import MetricName
from glitchlings.attack import Attack

print(MetricName.NED.value)  # "normalized_edit_distance"

# Get the function for a metric
ned_func = MetricName.NED.func

# Get all default metrics as a dict
attack = Attack(Typogre(), metrics=MetricName.defaults())
```

| Enum | Value | Description |
|------|-------|-------------|
| `MetricName.JSD` | `jensen_shannon_divergence` | How different the mix of tokens is |
| `MetricName.NED` | `normalized_edit_distance` | How many edits apart they are, from 0 to 1 |
| `MetricName.SR` | `subsequence_retention` | How much of the original survived |
| `MetricName.HD` | `entropy_delta` | Whether the tokens got more or less varied, from -1 to 1 |
| `MetricName.MSI` | `merge_split_index` | Whether the tokens got split up or merged, from 0 to 1 |

## Token-level analysis

You can also ask the result exactly what changed:

```python linenums="1"
result = attack.run("Hello world")

# Get tokens that changed
changes = result.get_changed_tokens()  # [(orig, corrupted), ...]

# Get positions of mutations
positions = result.get_mutation_positions()  # [0, 3, 5, ...]

# Get detailed alignment with operation markers
alignment = result.get_token_alignment()
# [{"index": 0, "original": "Hello", "corrupted": "He1lo", "changed": True, "op": "!"}, ...]
```

These compare position by position, so once the corrupted text gains or loses a token, everything after it counts as changed. For a batch, pass `batch_index` to say which item you mean.

## Sweeps and searches

One run only tells you about one seed and one set of parameters. `SeedSweep` runs a lot of seeds and `GridSearch` runs a lot of settings:

```python linenums="1"
from glitchlings import SeedSweep, GridSearch, Typogre

# SeedSweep: how much does it move around?
sweep = SeedSweep(Typogre(rate=0.05), tokenizer="cl100k_base")
result = sweep.run("Hello world", seeds=range(100))
print(result.aggregate_stats["normalized_edit_distance"])
# {"mean": 0.15, "std": 0.02, "min": 0.10, "max": 0.22, "median": 0.14}

# GridSearch: which rate does the most damage?
grid = GridSearch(Typogre, param_grid={"rate": [0.01, 0.05, 0.1, 0.2]})
result = grid.run("Hello world", rank_by="normalized_edit_distance", minimize=False)
print(f"Most damage at rate: {result.best_point.params['rate']}")
```

[Analysis Tools](analysis-tools.md) covers both of those and the two comparison functions above, including how to get the results into CSV or pandas.

## From the terminal

`--attack` gives you the metrics and token counts. `--report` gives you those plus every token.

```bash
# The short version, as JSON
glitchlings --attack --sample

# The long version, as YAML
glitchlings --report --format yaml "Corrupt me"

# With a particular tokenizer
glitchlings --attack --tokenizer cl100k_base --sample

# Into a file
glitchlings --report -t gpt-4 -o report.json "Corrupt me"
```

## Choosing a tokenizer

If you don't pick one, Attack uses tiktoken's `o200k_base`, then `cl100k_base` if it can't have that. tiktoken comes with `glitchlings[tok]`. Without it you get a whitespace splitter, which is fine for poking around but can't tell you anything about subwords.

You can pass:

- a tiktoken encoding or model name, like `"gpt2"` or `"gpt-4"`
- the name of a tokenizer on the Hugging Face Hub, or a `tokenizers.Tokenizer` you already have
- anything of your own with an `encode` that returns `(tokens, ids)` and a `decode`

### Tokenizer caching

Loading a tokenizer takes a while, so once you've used one by name it stays cached for the next `Attack`. The cache holds 16 and drops whichever one you haven't touched in the longest time.

```python linenums="1"
from glitchlings.attack import (
    clear_tokenizer_cache,
    get_tokenizer_cache_info,
)

# See what's in there
info = get_tokenizer_cache_info()
print(f"Cached: {info['size']} / {info['max_size']}")
print(f"Keys: {info['cached_keys']}")

# Throw it all out
cleared = clear_tokenizer_cache()
print(f"Cleared {cleared} cached tokenizers")
```

If you want a fresh one just this once:

```python linenums="1"
from glitchlings.attack.tokenization import resolve_tokenizer

tokenizer = resolve_tokenizer("cl100k_base", use_cache=False)
```

## When you've got a lot of text

### Lots of texts

`run_stream()` takes an iterator and hands you results one at a time, so you never have to hold them all in memory:

```python linenums="1"
from glitchlings import Typogre
from glitchlings.attack import Attack

attack = Attack(Typogre(rate=0.05))

def load_texts():
    for line in open("large_corpus.txt"):
        yield line.strip()

for result in attack.run_stream(load_texts()):
    print(f"NED: {result.metrics['normalized_edit_distance']:.4f}")
```

### One enormous text

`run_streaming_result()` lets you go through the tokens a window at a time:

```python linenums="1"
result = attack.run_streaming_result(very_long_text, window_size=5000)

for window in result.stream_input_tokens():
    print(f"Window {window.start_index}: {len(window.tokens)} tokens")
    if window.is_last:
        print("That's the last one")

input_count, output_count = result.get_token_count()
print(f"Tokens: {input_count} -> {output_count}")

# Before and after, side by side
for input_window, output_window in result.stream_token_pairs():
    ...
```

!!! warning "Memory Usage"
    This doesn't save you any memory. The tokens are all still in there, you just get to look at them in smaller pieces. If memory's the problem, split up the text and use `run_stream()`.

### Just the metrics

If you don't care about the tokens themselves, leave them out:

```python linenums="1"
result = attack.run(text, include_tokens=False)
print(result.metrics)  # Still all there
print(result.input_tokens)  # []
print(result.output_tokens)  # []

# Works for batches and streams too
results = attack.run_batch(texts, include_tokens=False)
for result in attack.run_stream(texts, include_tokens=False):
    print(result.metrics["normalized_edit_distance"])
```

## Measuring the tokenizer itself

You don't need to corrupt anything to use these. They tell you how well a tokenizer fits a piece of text:

```python linenums="1"
from glitchlings.attack import (
    compression_ratio,
    characters_per_token,
    token_entropy,
    vocabulary_utilization,
    unknown_token_rate,
    analyze_tokenizer,
)
from glitchlings.attack.tokenization import resolve_tokenizer

tokenizer = resolve_tokenizer("cl100k_base")
text = "Hello, world! This is a test."
tokens, token_ids = tokenizer.encode(text)
```

| Metric | What it is | How to read it |
|--------|-------------|----------------|
| `compression_ratio` | UTF-8 bytes per token | Higher means each token is carrying more |
| `characters_per_token` | Characters per token | Higher means you need fewer tokens |
| `token_entropy` | Shannon entropy of the tokens | Higher means they're used more evenly |
| `vocabulary_utilization` | Unique ratio, repetition rate, ID spread | How much of the vocabulary your text reaches |
| `unknown_token_rate` | Share of tokens it didn't recognize | Higher means it's never seen text like yours |

### One at a time

```python linenums="1"
print(f"Bytes/token: {compression_ratio(text, tokens):.2f}")
print(f"Chars/token: {characters_per_token(text, tokens):.2f}")

print(f"Entropy: {token_entropy(tokens):.4f} bits")

stats = vocabulary_utilization(tokens, token_ids)
print(f"Unique ratio: {stats['unique_ratio']:.2%}")
print(f"Max token ID: {stats['max_id']:.0f}")
print(f"ID spread: {stats['id_spread']:.2f}")

unk_rate = unknown_token_rate(tokens)
if unk_rate > 0.05:
    print(f"Warning: {unk_rate:.1%} unknown tokens")
```

### All at once

```python linenums="1"
stats = analyze_tokenizer(text, tokenizer)
for key, value in stats.items():
    print(f"{key}: {value:.4f}")
```

You get back a dictionary with `compression_ratio`, `characters_per_token`, `token_entropy`, `unknown_token_rate`, `unique_ratio`, `repetition_rate`, `max_id`, `id_spread`, and `token_count`.

### In bulk

Each metric has a `batch_` version:

```python linenums="1"
from glitchlings.attack import (
    batch_compression_ratio,
    batch_token_entropy,
    batch_vocabulary_utilization,
)

texts = ["Hello world", "Goodbye world", "Testing 123"]
batch_data = [tokenizer.encode(t) for t in texts]
token_batches = [d[0] for d in batch_data]
id_batches = [d[1] for d in batch_data]

ratios = batch_compression_ratio(texts, token_batches)
entropies = batch_token_entropy(token_batches)
vocab_stats = batch_vocabulary_utilization(token_batches, id_batches)

for i, text in enumerate(texts):
    print(f"{text}: ratio={ratios[i]:.2f}, entropy={entropies[i]:.4f}")
```

## Bring your own metrics

A metric is a function that takes two token sequences (or two batches of them) and returns a float (or a list of floats). Put yours in a dict and pass it as `metrics`. That replaces the built-in ones, so if you want both, start from `MetricName.defaults()` and add to it.

## Built-in metric reference

All five are computed in Rust. Here's what each one is for, and the math if you want it.

### Which one do I want?

| If you're asking... | Use |
|---------------------------|-----------------|
| How bad is it? | **NED** (Normalized Edit Distance) |
| Are these even the same kinds of tokens? | **JSD** (Jensen-Shannon Divergence) |
| How much of the original is left? | **SR** (Subsequence Retention) |
| Did it get more repetitive, or less? | **HD** (Entropy Delta) |
| Did my words get chopped up? | **MSI** (Merge-Split Index) |

When in doubt, start with NED. It's the easiest one to explain to somebody else, and it notices almost everything.

### Jensen-Shannon Divergence (JSD)

**Range:** 0 (the same mix of tokens) to 1 (nothing in common)

Throw both token sequences in a bag, shake them up, and compare the bags. JSD doesn't care what order the tokens came in, only how often each one shows up. It's related to KL-divergence, but it's symmetric and it can't run off to infinity.

**The math:** take the token sequences $A$ and $B$ and turn them into probability distributions $P$ and $Q$, where each token's probability is its count over the total:

$$P(t) = \frac{\text{count}_A(t)}{|A|}, \quad Q(t) = \frac{\text{count}_B(t)}{|B|}$$

Mix the two together:

$$M(t) = \frac{1}{2}(P(t) + Q(t))$$

JSD is the average KL-divergence from each one to the mixture:

$$\text{JSD}(P \| Q) = \frac{1}{2} D_{\text{KL}}(P \| M) + \frac{1}{2} D_{\text{KL}}(Q \| M)$$

where KL-divergence is:

$$D_{\text{KL}}(P \| M) = \sum_{t} P(t) \log_2 \frac{P(t)}{M(t)}$$

**How to read it:**

- **0.0**: the same tokens in the same proportions
- **Around 0.1 to 0.3**: a few tokens changed
- **0.5 and up**: this is a different vocabulary now
- **1.0**: not one token in common

Swap mode on [Rushmore](glitchlings/rushmore.md) can scramble a whole paragraph and barely move this number. If that's a problem, you want NED.

---

### Normalized Edit Distance (NED)

**Range:** 0 (identical) to 1 (completely different)

How many tokens would you have to insert, delete or replace to get from one to the other? NED is that number, divided by the length of the longer one.

**The math:** it's the Levenshtein distance $d(A, B)$, worked out by dynamic programming:

$$d_{i,j} = \begin{cases}
j & \text{if } i = 0 \\
i & \text{if } j = 0 \\
d_{i-1,j-1} & \text{if } A_i = B_j \\
1 + \min(d_{i-1,j}, d_{i,j-1}, d_{i-1,j-1}) & \text{otherwise}
\end{cases}$$

and then scaled by the longer sequence:

$$\text{NED}(A, B) = \frac{d(A, B)}{\max(|A|, |B|)}$$

Two empty sequences score 0. If only one of them is empty, that's a 1.

**How to read it:** it's about the fraction of tokens you'd have to fix. At 0.1 you're fixing one in ten, at 0.5 you're fixing half of them, and at 1.0 you're better off starting over. It notices changes in the words and changes in the order, which is why it's a good default.

---

### Subsequence Retention (SR)

**Range:** 0 (nothing survived) to 1 (everything did). This is the one where higher is better.

How much of the original is still in there, in the right order?

**The math:** find the length of the longest common subsequence, $\text{LCS}(A, B)$, by dynamic programming:

$$L_{i,j} = \begin{cases}
0 & \text{if } i = 0 \text{ or } j = 0 \\
L_{i-1,j-1} + 1 & \text{if } A_i = B_j \\
\max(L_{i-1,j}, L_{i,j-1}) & \text{otherwise}
\end{cases}$$

and divide by the length of the original:

$$\text{SR}(A, B) = \frac{\text{LCS}(A, B)}{|A|}$$

An empty original scores 1 (there was nothing to lose), and an empty output scores 0.

**How to read it:** 0.8 means 80% of the original tokens made it through in order. It doesn't mind extra tokens, so if the original is all still there with a bunch of junk mixed in, you'll get a perfect 1.0. NED would complain about the junk.

---

### Entropy Delta (HD)

**Range:** -1 (more repetitive) to 1 (more varied)

Typos tend to turn a few common tokens into a lot of strange ones, which pushes this up. If your text is collapsing into the same token over and over, it goes down.

**The math:** start with the Shannon entropy of each token sequence:

$$H(X) = -\sum_{t} P(t) \log_2 P(t)$$

where $P(t)$ is the probability of token $t$ in that sequence. Take the difference:

$$\Delta H = H(\text{corrupted}) - H(\text{original})$$

Then divide by the most entropy you could possibly have with the combined vocabulary $V$, so it stays between -1 and 1:

$$H_{\max} = \log_2 |V|$$

$$\text{HD} = \frac{\Delta H}{H_{\max}}$$

If there's only one token in the whole vocabulary, or none, you get 0.

**How to read it:** the sign is the interesting part. Around 0.3 in either direction is a change you'd notice if you looked. It says nothing about whether the text is *right*, so read it next to one of the others.

---

### Merge-Split Index (MSI)

**Range:** 0 (same number of tokens) to 1 (one side has nothing in it)

A word your tokenizer knows is one token. Put a typo in it and it might be four. MSI estimates how much of that went on, splits (1→k) and merges (k→1) both.

**The math:** count the tokens that survived:

$$\text{preserved} = \text{LCS}(A, B)$$

Everything else changed, on one side or the other:

$$\text{changed}_A = |A| - \text{preserved}$$

$$\text{changed}_B = |B| - \text{preserved}$$

A plain substitution adds one to each side, so whatever's left over must be splitting or merging:

$$\text{events} = |\text{changed}_A - \text{changed}_B|$$

And scale it by the longer sequence:

$$\text{MSI} = \frac{\text{events}}{\max(|A|, |B|)}$$

If $\text{changed}_A$ is bigger, tokens got merged. If $\text{changed}_B$ is bigger, they got split. Two empty sequences score 0, and if only one is empty, that's a 1.

**How to read it:** the survivors cancel out, so this works out to the difference in token count over the longer length. An MSI of 0.2 means one version is 20% shorter than the other. It also means that splits in one place can hide merges in another, so a 0 doesn't prove nothing happened. Check it against NED.

A high MSI with text you can still read is a good sign that you're upsetting the tokenizer more than the reader.
