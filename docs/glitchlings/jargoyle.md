# Jargoyle

*"Uh oh. The worst person you know just bought a thesaurus."*

Jargoyle swaps your words for other words. Sometimes they're synonyms, sometimes they're near-synonyms, and with some of the themed dictionaries they're only vaguely acquainted. You end up with text that means approximately the same thing but reads like it was written by someone who's trying too hard.

## Stats

| Attribute | Value |
|-----------|-------|
| **Scope** | Word |
| **Attack Order** | Normal |
| **Signature** | Dictionary-based word swaps |

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lexemes` | str | `"synonyms"` | Which dictionary to swap from |
| `mode` | str | `"drift"` | `"drift"` picks a replacement at random, `"literal"` always takes the first one |
| `rate` | float | 0.01 | How many of the words it knows to swap. It always swaps at least one if it can. |
| `seed` | int | None | For getting the same result twice |

## Bundled Dictionaries

| Dictionary | What's in it | For example |
|------------|-------------|---------------|
| `synonyms` | Ordinary synonyms | quick → swift, fast → rapid |
| `colors` | Colors and their neighbors on the palette | red → crimson, blue → azure |
| `corporate` | Business jargon, and what it means | leverage → utilize, bandwidth → capacity |
| `academic` | Scholarly vocabulary, and what it means | elucidate → clarify, bifurcate → split |
| `cyberpunk` | Neon-drenched slang | computer → deck, hacker → netrunner |
| `lovecraftian` | Cosmic horror | ancient → eldritch, ocean → abyss |

Which way they go matters. `corporate` and `academic` look for the jargon and swap in something plainer, so they'll translate a memo but they won't turn your text into one.

### Custom Dictionaries

Drop a `*.json` file into `assets/lexemes/` and Jargoyle will pick it up. It looks like this:

```json
{
  "word": ["synonym1", "synonym2", "synonym3"],
  "another": ["replacement"]
}
```

To see what's available:

```python
from glitchlings.zoo.jargoyle import list_lexeme_dictionaries
print(list_lexeme_dictionaries())
```

## Modes

**`drift`** (the default) picks a replacement at random. Set a `seed` and it'll pick the same ones next time.

**`literal`** always takes the first replacement in the list. Call Jargoyle on its own in this mode and it swaps every word it knows, whatever you set `rate` to, so there's nothing left to chance. In a `Gaggle`, `rate` still counts.

## Examples

The outputs in the comments are there to give you the idea. What you get will depend on the seed.

```python
from glitchlings import Jargoyle

# Ordinary synonyms
jarg = Jargoyle(rate=1.0, seed=42)
jarg("The quick fox jumps fast over the lazy dog")
# "The swift fox leaps rapid over the lazy dog"

# Repaint everything
colors = Jargoyle(lexemes="colors", rate=1.0, seed=42)
colors("The red car drove past the blue house")
# "The crimson car drove past the azure house"

# Translate from the corporate
corp = Jargoyle(lexemes="corporate", mode="literal")
corp("Do you have the bandwidth to leverage this deliverable?")
# "Do you have the capacity to utilize this output?"

# Cosmic horror mode
eldritch = Jargoyle(lexemes="lovecraftian", rate=1.0, seed=42)
eldritch("The ancient book spoke of strange rituals beneath the ocean")
# "The eldritch tome spoke of unearthly rites beneath the abyss"
```

## When to Use Jargoyle

- **You suspect your model is matching words instead of meaning.** Swap the words and see if the answer changes.
- **Your users don't talk like your training data.** Synonyms are a cheap way to find out how much that matters.
- **You want more training data.** Same example, different vocabulary, as long as you check that the label still holds.

!!! tip "Usage Tips"
    - Start low, around `rate=0.01`. It adds up faster than you'd think.
    - Synonyms are chosen without regard for context, connotation or good taste. If the exact meaning matters to your task, read some of the output before you trust it.
    - Jargoyle changes what words mean and [Wherewolf](wherewolf.md) changes how they're spelled. Stack them if you want both at once.

## Works Well With

[Wherewolf](wherewolf.md) for homophones, [Pedant](pedant.md) for unwanted grammar advice, and [Rushmore](rushmore.md) for dropping words altogether. You can see Jargoyle at four different rates in the [Visual Gallery](../glitchling-gallery.md).
