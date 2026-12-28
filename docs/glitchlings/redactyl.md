# Redactyl

*"Oops, that was my black highlighter. Some things are better left ████████."*

Redactyl blacks out your words like a FOIA office with something to hide. The text is still there, technically. You just can't read it anymore.

## Stats

| Attribute | Value |
|-----------|-------|
| **Scope** | Word |
| **Attack Order** | Normal |
| **Signature** | Block character redaction |

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `replacement_char` | str | `"█"` | What to black words out with |
| `rate` | float | 0.025 | How many of the words to redact. It always gets at least one. |
| `merge_adjacent` | bool | False | Join redacted neighbors into one long bar |
| `seed` | int | 151 | For getting the same result twice |
| `unweighted` | bool | False | Treat every word the same instead of going for the long ones |

## Behavior

Each redacted word gets replaced with the same number of blocks, so you can still tell how long it was. Punctuation stays put.

**Long words go first.** Real redactions tend to hit names, places and technical terms, and those tend to be longer, so Redactyl leans the same way. Set `unweighted=True` if you'd rather it picked fairly.

**Merging.** With `merge_adjacent=True`, neighboring redactions run together into a single bar, the way they do on a page somebody really doesn't want you to read. Punctuation between two words keeps their bars apart.

## Examples

The outputs in the comments are there to give you the idea. What you get will depend on the seed.

```python
from glitchlings import Redactyl

# A light touch
redact = Redactyl(rate=0.35, seed=42)
redact("The secret meeting occurred at midnight in the warehouse")
# "The ██████ meeting occurred at ████████ in the █████████"

# Continuous bars for that FOIA aesthetic
foia = Redactyl(rate=0.6, merge_adjacent=True, seed=42)
foia("Agent Smith met Agent Jones at the classified location")
# "Agent █████ met ██████████ at the ██████████████████"

# For terminals that struggle with Unicode
safe = Redactyl(replacement_char="X", rate=0.4, seed=42)
safe("Redacted content here")
# "XXXXXXXX content here"

# Asterisks, like a password field
stars = Redactyl(replacement_char="*", rate=0.7, seed=42)
stars("Sensitive information follows")
# "********* *********** follows"
```

## When to Use Redactyl

- **You want to know what your model does when it doesn't have all the information.** Does it say so, or does it make something up?
- **You work with legal or historical archives.** Real ones come with redactions already installed.
- **You think your classifier is cheating off a few keywords.** Black them out and see how it does.

!!! tip "Usage Tips"
    - The default rate is light. For something that looks properly classified, try 0.1 to 0.2.
    - If `█` renders badly for you, use `replacement_char="_"` or `"*"`.
    - Pair it with [Scannequin](scannequin.md) for documents that were redacted, photocopied, and then left in a basement.

!!! warning "Nothing to Redact"
    If there isn't a single word in the text (an empty string, or nothing but punctuation), Redactyl raises a `ValueError`. Catch it if you're running over data you haven't looked at.

## Works Well With

[Scannequin](scannequin.md) for the basement, [Rushmore](rushmore.md) for deleting words outright, and [Zeedub](zeedub.md) for tampering nobody can see. You can see Redactyl at four different rates in the [Visual Gallery](../glitchling-gallery.md).
