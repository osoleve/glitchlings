# Rushmore

*"I accidentally an entire word. You shouldn't have waited until the last minute to write that paper."*

Rushmore is what happens when you're in a hurry. It drops words, repeats words, and swaps words with their neighbors, one at a time or all three at once.

## Stats

| Attribute | Value |
|-----------|-------|
| **Scope** | Word |
| **Attack Order** | Normal |
| **Signature** | Multi-mode word attacks |

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `modes` | str or list | `"delete"` | `"delete"`, `"duplicate"`, `"swap"`, a list of them, or `"all"` |
| `rate` | float | None | One rate for every mode you've turned on |
| `delete_rate` | float | 0.01 | How many words to delete |
| `duplicate_rate` | float | 0.01 | How likely each word is to get repeated |
| `swap_rate` | float | 0.5 | How likely each pair of neighbors is to trade places |
| `unweighted` | bool | False | Treat every word the same instead of going for the short ones |
| `seed` | int | None | For getting the same result twice |

A mode's own rate beats `rate`, and `rate` beats the defaults in the table.

## Attack Modes

### Delete Mode

Takes words out entirely. Good for simulating hasty editing, dropped packets, or just not finishing your

```python
from glitchlings import Rushmore

delete = Rushmore(modes="delete", rate=0.4, seed=42)
delete("I found myself transformed in his bed")
# "I found transformed his bed"
```

!!! note "First Word Protection"
    The first word never gets deleted. If you need it to be fair game, put a throwaway word in front of it.

!!! note "Small Numbers"
    Delete mode rounds down. If `rate` times the number of words comes to less than 1, nothing happens, so a rate of 0.01 won't do anything to a paragraph under a hundred words.

### Duplicate Mode

Says a word twice, like a nervous typist or a bad paste.

```python
dup = Rushmore(modes="duplicate", rate=0.3, seed=42)
dup("The quick brown fox jumps over")
# "The quick quick brown fox jumps over over"
```

### Swap Mode

Walks through the text two words at a time and swaps some of the pairs. The words all survive, they're just in the wrong order.

```python
swap = Rushmore(modes="swap", rate=0.7, seed=42)
swap("The quick brown fox jumps over the lazy dog")
# "quick The brown fox over jumps lazy the dog"
```

### All Together Now

```python
# All three modes
chaos = Rushmore(modes="all", rate=0.05, seed=42)

# Or pick your favorites
chaos = Rushmore(modes=["delete", "duplicate"], rate=0.05, seed=42)
```

`"all"` deletes, then duplicates, then swaps. If you pass a list, they run in the order you wrote them.

## Examples

The outputs in the comments on this page are there to give you the idea. What you get will depend on the seed.

```python
from glitchlings import Rushmore

# Classic deletion (the original Rushmore)
rush = Rushmore(rate=0.2, seed=42)
rush("He found himself transformed in his bed into a horrible vermin")
# "He found himself transformed his bed into horrible vermin"

# A different rate for each mode
fine = Rushmore(
    modes="all",
    delete_rate=0.02,
    duplicate_rate=0.01,
    swap_rate=0.1,
    seed=42
)

# Good luck
wild = Rushmore(modes="all", rate=0.2, seed=42)
```

## When to Use Rushmore

- **You're testing grammar correction.** Missing and doubled words are some of the most common mistakes there are, and spellcheckers don't see them.
- **Your text comes off a wire.** Corrupted logs and half-delivered messages have holes in them too.
- **You want to know if word order matters to your model.** Swap mode will tell you, and sometimes you won't like the answer.

!!! tip "Usage Tips"
    - A little goes a long way. People notice a missing word much faster than a missing letter.
    - Deletes and duplicates go for short words first, since those are the ones people really drop and double. Set `unweighted=True` to spread it around.
    - All three modes at a high rate gets you something close to word salad. That might be what you're after!

## Legacy Glitchlings

Rushmore ate two other glitchlings. If you miss them:

| It used to be | Now it's |
|-------------|--------------------------|
| `Rushmore` (old) | `Rushmore(modes="delete")` |
| `Reduple` | `Rushmore(modes="duplicate")` |
| `Adjax` | `Rushmore(modes="swap")` |

## Works Well With

[Redactyl](redactyl.md) covers words up instead of dropping them, [Jargoyle](jargoyle.md) replaces them, and [Typogre](typogre.md) goes after whatever's left. You can see Rushmore at four different rates in the [Visual Gallery](../glitchling-gallery.md).
