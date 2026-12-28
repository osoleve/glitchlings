# Zeedub

*"I'm invoking my right to remain silent."*

Zeedub hides zero-width characters inside your words. They're real characters, they just don't take up any space, so the text looks exactly the same to you and nothing like it to your tokenizer.

- **Scope**: character level (goes last, after the other character glitchlings).
- **Signature**: `Zeedub(rate=0.02, visibility="glyphless", placement="random", max_consecutive=4, characters=None, seed=None)`.

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rate` | float | 0.02 | How many of the possible spots get something hidden in them |
| `visibility` | str | `"glyphless"` | Which characters to hide |
| `placement` | str | `"random"` | Where they're allowed to go |
| `max_consecutive` | int | 4 | How many spots in a row can get one (0 for no limit) |
| `characters` | list | None | Your own set of characters, in place of the `visibility` ones |
| `seed` | int | None | For getting the same result twice |

## Placement Modes

- **`random`** (default): between any two characters that aren't whitespace. No manners at all.

- **`grapheme_boundary`**: only between whole characters as a reader would count them, so it never lands between a letter and its accent. Safer if you have to render the result. It follows the segmentation rules in Unicode Standard Annex #29.

- **`script_aware`**: the zero-width joiner and non-joiner (ZWJ and ZWNJ) mean something in some writing systems, so this only puts them where they could plausibly belong:
    - next to Arabic script
    - next to Indic scripts (Devanagari, Bengali, Tamil and so on)
    - next to emoji

    The other characters still go anywhere.

## Visibility Modes

- **`glyphless`** (default): nothing to see here.
    - U+200B Zero Width Space (ZWSP)
    - U+200C Zero Width Non-Joiner (ZWNJ)
    - U+200D Zero Width Joiner (ZWJ)
    - U+FEFF Byte Order Mark (BOM)
    - U+2060 Word Joiner (WJ)
    - U+034F Combining Grapheme Joiner (CGJ)

- **`with_joiners`**: all of those, plus variation selectors VS1–VS16 (U+FE00–U+FE0F). They pick between alternate glyphs, so Zeedub only puts them after something that could have one: emoji, CJK ideographs and math symbols.

- **`semi_visible`**: all of *those*, plus some spaces that are so narrow you could miss them.
    - U+200A Hair Space
    - U+2009 Thin Space
    - U+202F Narrow No-Break Space

## The Safety

Zeedub stops after 4 in a row by default. Long runs of invisible characters can hang a text renderer, make your cursor act haunted, and bury a tokenizer in tokens that don't say anything. If that's what you're here to study, set `max_consecutive=0`.

## Examples

```python
from glitchlings import Zeedub

# Out of the box
z = Zeedub(rate=0.02, seed=42)
result = z("Hello world")

# Leave the accents alone
z = Zeedub(rate=0.05, placement="grapheme_boundary", seed=42)
result = z("café résumé")

# Joiners only where they'd make sense
z = Zeedub(rate=0.1, placement="script_aware", seed=42)
result = z("Hello مرحبا नमस्ते")  # ZWJ/ZWNJ only in the Arabic and Devanagari

# Variation selectors, for the emoji people
z = Zeedub(rate=0.1, visibility="with_joiners", seed=42)
result = z("Hello 👋 world")

# Safety off
z = Zeedub(rate=0.5, max_consecutive=0, seed=42)
result = z("test")
```

!!! tip "Usage Tips"
    - You can't see what it did, so print `repr(result)` when you're debugging. Trust me.
    - Keep `rate` between 0.005 and 0.02 if you want to be subtle. Well, subtler.
    - Use `placement="grapheme_boundary"` if your text has combining characters or emoji in it and you'd like them to survive.
    - Use `placement="script_aware"` for multilingual text.
    - If you only care about one particular character, pass it in `characters`.

## References

- [Unicode Standard Annex #29: Unicode Text Segmentation](https://www.unicode.org/reports/tr29/): the boundary rules `grapheme_boundary` follows
- [Unicode Technical Report #36: Unicode Security Considerations](https://www.unicode.org/reports/tr36/): what's supposed to be invisible, and why that's a problem

## Works Well With

[Mim1c](mim1c.md) for characters you can see but shouldn't trust, and [Redactyl](redactyl.md) for hiding things a lot less politely. You can see (or not see) Zeedub at four different rates in the [Visual Gallery](../glitchling-gallery.md).
