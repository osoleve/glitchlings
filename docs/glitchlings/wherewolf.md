# Wherewolf

*"Did you hear what I heard? Or did you here what I herd?"*

Wherewolf swaps words for their homophones. Read the result out loud and it's perfect. Read it on the page and it's a mess, which is a problem if your model has only ever met the page.

## Stats

| Attribute | Value |
|-----------|-------|
| **Scope** | Word |
| **Attack Order** | Early |
| **Signature** | Phonetic word substitution |

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rate` | float | 0.02 | How likely each word with a homophone is to get swapped |
| `seed` | int | None | For getting the same result twice |

## Behavior

Wherewolf works from a curated list of a few hundred homophone groups, in `assets/ekkokin_homophones.json`. Words that aren't on the list are safe.

Casing carries over, so "Their" becomes "There" and "KNIGHT" becomes "NIGHT".

## Examples

The outputs in the comments are there to give you the idea. What you get will depend on the seed.

```python
from glitchlings import Wherewolf

wolf = Wherewolf(rate=0.5, seed=42)

wolf("The knight rode through the night")
# "The night road through the knight"

wolf("I knew the new gnu")
# "Eye new the knew gnu"

wolf("They're going to their house over there")
# "There going to they're house over their"
```

## When to Use Wherewolf

- **You're testing a spellchecker.** Every word is a real word, so the naive ones miss all of it.
- **Your text started out as speech.** Transcripts get homophones wrong all the time.
- **You want to know whether your model hears the words.** Sounding it out is an easy fix for a person, and a good question to ask a tokenizer.

!!! tip "Usage Tips"
    - 0.02 to 0.05 looks like something a person would write. Past that, it looks like a bit.
    - Most words don't have a homophone, so short texts can come out untouched. Turn the rate up if you need to see something happen.
    - Use it alone if homophones are what you're studying. Otherwise it stacks nicely with [Typogre](typogre.md).

## Works Well With

[Typogre](typogre.md) for typos on top, [Jargoyle](jargoyle.md) for swapping what the words mean, and [Scannequin](scannequin.md) for swapping what they look like. You can see Wherewolf at four different rates in the [Visual Gallery](../glitchling-gallery.md).
