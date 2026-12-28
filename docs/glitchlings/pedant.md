# Pedant

*"Learned that 'me' is wrong and now overcorrects everywhere."*

Pedant is a grammar zealot, or so it thinks. Give it one of the Pedant Stones and it evolves into something with a much more specific complaint about your writing.

- **Scope**: word level (goes late).
- **Signature**: `Pedant(stone="Hypercorrectite", seed=None)`.

## The Stones

| Stone | Evolves into | And then it... |
|-------|--------------|----------------|
| `Hypercorrectite` (default) | **Andi** | overcorrects "me" to "I" after a preposition: "between you and me" → "between you and I" |
| `Unsplittium` | **Infinitoad** | rescues split infinitives that were doing fine: "to boldly go" → "boldly to go" or "to go boldly" |
| `Coeurite` | **Aetheria** | brings back ligatures and diaereses: "cooperate" → "coöperate", "aesthetic" → "æsthetic" |
| `Curlite` | **Apostrofae** | trades straight quotes for fancy ones |
| `Oxfordium` | **Commama** | insists on the serial comma in simple lists |

## Parameters

- `stone` (default `"Hypercorrectite"`): a `PedantStone`, or the stone's name as a string. The name has to be spelled and capitalized exactly right, which seems fair. You can also call this parameter `form` or `stone_name`.
- `seed` (optional): some of the evolutions make choices. Infinitoad picks which side of the verb to put the adverb on, Aetheria decides which words deserve a diaeresis, and Apostrofae picks a style of quote. In a `Gaggle`, the gaggle's seed takes care of it.

There's no `rate`. Pedant doesn't let things slide.

!!! tip "Usage Tips"
    - Import `PedantStone` if you want your editor to autocomplete the stones. Otherwise a string is fine.
    - Apostrofae's idea of a fancy quote includes guillemets and corner brackets, so if you wanted plain curly quotes, check what your seed gives you.

## Examples

```python
from glitchlings import Pedant
from glitchlings.zoo.pedant import PedantStone

# Hypercorrect the pronouns
andi = Pedant(stone=PedantStone.HYPERCORRECTITE, seed=404)
andi("between you and me")  # "between you and I"

# "Correct" the split infinitives
infinitoad = Pedant(stone=PedantStone.UNSPLITTIUM, seed=404)
infinitoad("to boldly go")  # "boldly to go" or "to go boldly"

# Fancy quotes
apostrofae = Pedant(stone=PedantStone.CURLITE, seed=404)
apostrofae('"Mind the gap," she whispered.')
```

## Linguistic References

People really do this, and linguists have written about why:

- Collins, P. (2022). "Hypercorrection in English: an intervarietal corpus-based
  study." *English Language & Linguistics*, 26(2), 279-305.
- Labov, W. (1966). "Hypercorrection by the Lower Middle Class as a Factor in
  Linguistic Change." *Sociolinguistic Patterns*.
- Angermeyer, P.S. & Singler, J.V. (2003). "The case for politeness: Pronoun
  variation in co-ordinate NPs in object position in English." *Language
  Variation and Change*, 15, 171-209.
