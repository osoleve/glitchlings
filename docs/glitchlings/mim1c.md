# Mim1c

*"Wait, was that an 'a' or an 'а'? Looks the same to me..."*

It isn't the same. One of those is Latin and the other is Cyrillic, and Mim1c put it there. It swaps characters for Unicode homoglyphs, which are different characters that look nearly identical. A person reads right past them. String comparisons, parsers and keyword filters do not.

- **Scope**: character level (goes last, after everybody's done inserting and deleting).
- **Signature**: `Mim1c(rate=0.02, classes=None, banned_characters=None, mode="mixed_script", max_consecutive=3, seed=None)`.
- **Behavior**: replaces letters and digits with lookalikes (`A → Α`, `e → е`). It draws on Latin, Greek and Cyrillic unless you tell it otherwise with `classes`. Pass `classes="all"` to use everything it's got.

## Substitution Modes

`mode` decides what counts as a lookalike:

| Mode | What it allows | Example |
|------|-------------|---------|
| `single_script` | Lookalikes from the same script (Latin→Latin). The safest one. | `l → ɭ` (Latin Extended) |
| `mixed_script` | Other scripts too (Latin↔Cyrillic↔Greek). The default, and the hardest to spot. | `H → Η` (Greek), `o → о` (Cyrillic) |
| `compatibility` | Same script, plus fullwidth, math alphanumerics and enclosed forms. | `H → Ｈ` (Fullwidth) |
| `aggressive` | All of the above. | Any of the above |

## Locality Control

`max_consecutive` limits how many characters in a row can be swapped, so your text doesn't come out looking like a ransom note. The default is 3. Set it to 0 if you want the ransom note.

## Script Affinity

When there's more than one lookalike to choose from, Mim1c leans toward the scripts that pass for each other best:

- Latin↔Cyrillic: 0.9
- Latin↔Greek: 0.8
- Cyrillic↔Greek: 0.7

!!! tip "Usage Tips"
    - Keep `rate` below 0.03 if a person still has to be able to read it.
    - Mim1c rounds down. A `rate` of 0.05 on a ten-letter string is half a letter, which is none.
    - If something in your pipeline rejects non-Latin scripts, use `mode="single_script"`. It also won't set off anything that looks for mixed scripts.
    - `banned_characters` rules out specific lookalikes, for when you know one of them breaks something downstream and you've already filed that bug.

## Examples

The outputs in the comments are there to give you the idea. What you get will depend on the seed.

```python
from glitchlings import Mim1c

# Default: mixed scripts, three in a row at most
mim1c = Mim1c(rate=0.2, seed=42)
print(mim1c("Hello World"))  # Ηello Wοrld (H→Η and o→ο, both Greek)

# Safe mode: same script only
safe_mim1c = Mim1c(rate=0.3, mode="single_script", seed=42)
print(safe_mim1c("Hello World"))  # Heɭɭo Worɭd (l→ɭ Latin Extended)

# Compatibility mode
compat_mim1c = Mim1c(rate=0.2, mode="compatibility", seed=42)
print(compat_mim1c("Hello World"))  # Ｈello Ｗorld (fullwidth)

# Everything, with no limits
chaos_mim1c = Mim1c(rate=0.5, mode="aggressive", max_consecutive=0, seed=42)
```

## When to Use Mim1c

- **You normalize Unicode before comparing strings.** Do you, though? Mim1c will find out.
- **You have a keyword filter.** Homoglyphs are a classic way around one, so you may as well try it before somebody else does.
- **You want to see what a tokenizer does with it.** One swapped letter can turn a familiar word into a pile of fragments.
- **You need adversarial examples that look clean.** These do.

## Works Well With

[Zeedub](zeedub.md) hides characters you can't see at all, [Typogre](typogre.md) makes the kind of mistakes you can, and [Scannequin](scannequin.md) also confuses lookalikes but has the excuse of being a scanner. You can see Mim1c at four different rates in the [Visual Gallery](../glitchling-gallery.md).
