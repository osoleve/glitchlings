# Determinism Guide

Same seed, same input, same output. Every time, on every machine. If you can't reproduce an experiment then you don't really have a result, and debugging corruption that changes every time you run it is a special kind of hell.

## How Seeds Work

Every glitchling has its own private `random.Random`. Nobody touches Python's global RNG, so glitchlings can't interfere with each other or with the rest of your code.

### Individual Glitchlings

Pass `seed=` when you construct one:

```python
from glitchlings import Typogre

typo = Typogre(rate=0.1, seed=42)
typo("Hello world")  # The same every time you run this script
typo("Hello world")  # The next draw from the same RNG, so it can come out different
```

Calling a lone glitchling moves its RNG along. If you want the first answer again, reset it:

```python
typo.reset_rng()
typo("Hello world")  # Back to the first output
```

(Jargoyle and Pedant are the exceptions. If you give them a seed, they use it fresh on every call.)

### Gaggles

Give the Gaggle one `seed=` and it works out a seed for everybody in it:

```python
from glitchlings import Gaggle, Typogre, Mim1c

gaggle = Gaggle([Typogre(rate=0.02), Mim1c(rate=0.01)], seed=404)
```

Those seeds come from three things: your master seed, each glitchling's name, and where it sits in the list.

!!! warning "Roster Order Matters"
    Shuffle the list and everybody gets a different seed, even if the master seed hasn't changed. If you need the same output, keep the same order.

A Gaggle of built-in glitchlings doesn't drift between calls the way a lone one does. The same text gets the same corruption no matter how many times you call it, or what you corrupted before it.

### Attack Helper

`Attack` works the same way:

```python
from glitchlings.attack import Attack
from glitchlings import Typogre

attack = Attack([Typogre(rate=0.02)], seed=404)
result = attack.run("Hello world")  # Reproducible
```

If you hand it a Gaggle or a Glitchling you already made, it works on a copy, so its seed doesn't leak into yours.

### Dataset Corruption

Datasets use the Gaggle's seed:

```python
from glitchlings import Gaggle, Typogre
from glitchlings.dlc.huggingface import GlitchedDataset

gaggle = Gaggle([Typogre(rate=0.02)], seed=404)
corrupted = gaggle.corrupt_dataset(dataset, columns=["text"])
```

What happens to a row depends on its text and the seed. Reordering the rows or changing the batch size won't change the corruption, and two identical rows get identical damage. If you're training for several epochs and want fresh noise in each one, you'll have to change the seed yourself.

### Rust

The corrupting itself happens in Rust, which gets handed the same seeds. There's nothing extra for you to do.

## Ways to Break It

This part is for when you're writing your own glitchling.

### Unstable Ordering

A set of strings can come out in a different order every time Python starts. Sort it before you sample from it:

```python
# BAD: order may vary
candidates = {word for word in text.split()}
selected = rng.sample(list(candidates), 3)

# GOOD: stable order
candidates = sorted(set(text.split()))
selected = rng.sample(candidates, 3)
```

### Global RNG State

Don't call `random.choice()` or `random.shuffle()` directly. Go through the glitchling's own `self.rng`:

```python
# BAD: touches global state
import random
selected = random.choice(options)

# GOOD: uses instance RNG
selected = self.rng.choice(options)
```

### Floating-Point Comparisons

Floating-point arithmetic isn't always exact, so if you're comparing a rate to a threshold, pick `<` or `<=` and use the same one everywhere.

### External Data

If you load data from files (a dictionary of homophones, say), sort it when you load it. Different machines can list the same directory in a different order.

## Finding the Leak

If you're getting different output for the same seed and input, check these in order:

1. **Sets.** Sort before you sample.
2. **Direct `random` calls.** Send them through `self.rng`.
3. **Candidate pools.** Sort before you shuffle or sample.
4. **Data files.** Sort on load.
5. **Ties.** If two things can sort equal, add another key.

`tests/core/test_glitchlings_determinism.py` runs the built-in glitchlings twice with the same seed and makes sure they agree with themselves. Add yours to it, then run it:

```bash
pytest tests/core/test_glitchlings_determinism.py -v
```

## See Also

- [Development Guide](development.md): the rest of the tests, and how to contribute
- [Attack Helper](attack.md): what Attack does with seeds
