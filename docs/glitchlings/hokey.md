# Hokey

**"She's so cooooooool"**

Hokey gets excited and stretches words out for emphasis, the way people do when they're typing at their friends. It doesn't grab words at random. "So" and "wow" and "cool" get stretched all the time in real life and "refrigerator" doesn't, so Hokey scores every word on how stretchable it is, finds the part of the word a person would lean on, and then decides how carried away to get.

- **Scope**: character level (goes first, before the other character-level glitchlings).
- **Signature**: `Hokey(rate=0.3, extension_min=2, extension_max=5, word_length_threshold=6, base_p=0.45, seed=None)`.
- **Behavior**:
  1. Splits the text into words, keeping the punctuation where it was.
  2. Gives each word a *Stretchability Score*, based on how often people stretch that word, what part of speech it looks like, the mood of the words around it, how it sounds, and whether there's something like a `!` nearby.
  3. Picks the best candidates in each clause according to `rate`. URLs, code and proper nouns get left alone.
  4. Finds the spot to stretch (usually the vowel, sometimes a trailing *s* or *m*) and rolls for how far to go.

If you want the weights and the formulas, they're in the [design spec](../hokey_design_spec.md).

## Parameters

- `rate` (float, default 0.3): how many of the stretchable words to stretch.
- `extension_min` / `extension_max` (ints, defaults 2 / 5): the fewest and the most extra letters to add.
- `word_length_threshold` (int, default 6): words longer than this get stretched less. They're not off limits.
- `base_p` (float, default 0.45): how restrained Hokey is. Turn it down for longer stretches.
- `seed` (int, optional): for getting the same result twice.

!!! tip "Usage Tips"
    - If you want mostly modest stretches with the occasional meltdown, lower `base_p` and leave the rest alone.
    - Lower `word_length_threshold` to stick to the short stuff ("so", "lol", "wow"). Raise it when you want verbs and adjectives to join the fun.
    - In a `Gaggle`, Hokey goes before the other character-level glitchlings, so Typogre gets to make typos in the stretched-out version.

## Examples

The outputs in the comments are there to give you the idea. What you get will depend on the seed.

```python
from glitchlings import Hokey
from glitchlings.zoo.hokey import extend_vowels

# Moderate emphasis
hokey = Hokey(seed=42)
hokey("This is so cool and fun!")
# "This is sooo cooool and fun!"

# There's a plain function too, if you don't need the glitchling
extend_vowels("wow that launch was so cool", rate=0.9, seed=7)

# Completely losing it
dramatic = Hokey(rate=0.7, extension_min=3, extension_max=8, base_p=0.3, seed=99)
dramatic("no way this is real!!!")
# "noooo waaaay this is reeeeaaaal!!!"
```
