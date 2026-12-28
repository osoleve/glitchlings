# Keyboard layouts

[Typogre](glitchlings/typogre.md) has enormous fingers, and every key it hits by accident has to be somewhere near the one it was aiming for. To know what's near what, it needs a map of your keyboard. You can't slip from `f` to `g` if nobody told you they're neighbors.

A few of those maps come in the box.

## Bundled layouts

| Layout | Region | Notes |
|--------|--------|-------|
| `CURATOR_QWERTY` | The default | Hand-drawn by the Curator. Letters only, with some digits and symbols among their neighbors |
| `QWERTY` | US English | The standard ANSI layout |
| `DVORAK` | US English | Vowels under one hand, on the home row |
| `COLEMAK` | US English | Somewhere between QWERTY and Dvorak |
| `AZERTY` | France / Belgium | Has `é`, `à` and friends on the number row |
| `QWERTZ` | Germany / Central Europe | Has `ä`, `ö`, `ü` and `ß` |
| `SPANISH_QWERTY` | Spain | Has `ñ` and `¡` |
| `SWEDISH_QWERTY` | Sweden / Nordic | Has `å`, `ä`, `ö`, and `<` beside the left Shift |

## Handing one to Typogre

Pass the name as `keyboard`:

```python
from glitchlings import Typogre

# German keyboard
typo = Typogre(rate=0.1, keyboard="QWERTZ", seed=42)
typo("Größe und Gemütlichkeit")

# French keyboard
typo_fr = Typogre(rate=0.1, keyboard="AZERTY", seed=42)
typo_fr("Café résumé")

# For the Dvorak person in your life
typo_dv = Typogre(rate=0.1, keyboard="DVORAK", seed=42)
typo_dv("The quick brown fox")
```

## Reading the maps yourself

If you're building your own glitchling, or you're just nosy:

```python
from glitchlings.util import KEYNEIGHBORS

qwertz = KEYNEIGHBORS.QWERTZ

# What's around 'z' on a German keyboard?
print(qwertz["z"])  # ['5', '6', '7', 't', 'u', 'f', 'g', 'h']

# Every key in the layout
print(list(qwertz.keys()))
```

!!! note "Lowercase only"
    The maps only have lowercase keys, so call `.lower()` before you look something up.

## Shift slippage

Set `shift_slip_rate` and Typogre will sometimes lean on Shift for too long, so "Hello" comes out as "HEllo".

```python
from glitchlings import Typogre

# No typos, just a sticky Shift key
typo = Typogre(rate=0.0, shift_slip_rate=0.3, seed=42)
typo("hello world")  # something like "HELlo world"
```

This uses a second map that says what each key turns into when Shift is down. Every bundled layout has one.

## Bringing your own

A layout is a dict that lists each key's neighbors, and a shift map is a dict from each key to its shifted self. `Typogre` itself only takes the name of a bundled layout, so a homemade one goes to the function underneath:

```python
from glitchlings.zoo.typogre import fatfinger

numpad = {
    "4": ["1", "5", "7"],
    "5": ["2", "4", "6", "8"],
    "6": ["3", "5", "9"],
    # ... and the rest of the keys
}

fatfinger("Call me at 555-0164", rate=0.2, layout=numpad, seed=42)
```

If a key isn't in your map, it never gets swapped for a neighbor, though it can still be dropped, doubled or shuffled. If you want Shift slippage as well, pass your own `shift_map` next to `shift_slip_rate`, otherwise you'll get the default keyboard's.

## Does the layout matter?

It decides which mistakes are possible:

- On **QWERTY**, you slip between `e` and `r`, `t` and `y`, `u` and `i`.
- On **AZERTY**, a missed `z` can turn into an `é`, which a QWERTY typist would have to work at.
- On **Dvorak**, `a`, `o`, `e`, `u` and `i` sit in a row, so the vowels get swapped for each other a lot.

If your users are typing on French keyboards, French typos are the ones to test with.

## See also

- [Typogre](glitchlings/typogre.md): the rest of its parameters, motor weighting included
- [Monster Manual](monster-manual.md): the full bestiary
