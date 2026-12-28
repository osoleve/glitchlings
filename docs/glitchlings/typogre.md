# Typogre

*"What a nice word. Would be a shame if something happened to it..."*

Typogre has fat fingers. It hits the key next to the one it wanted, drops letters, doubles them, puts them in the wrong order, loses spaces, and sometimes leans on Shift too long. You end up with text that looks like it was typed in a hurry by somebody who never learned to touch-type.

## Stats

| Attribute | Value |
|-----------|-------|
| **Scope** | Character |
| **Attack Order** | Early |
| **Signature** | Keyboard-adjacent typos |

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rate` | float | 0.02 | How many typos to make, as a fraction of the characters |
| `keyboard` | str | `"CURATOR_QWERTY"` | Which [keyboard](../keyboard-layouts.md) it's typing on |
| `shift_slip_rate` | float | 0.0 | How likely it is to start leaning on Shift |
| `shift_slip_exit_rate` | float | None | How quickly it lets go again (half of `shift_slip_rate` if you don't say) |
| `motor_weighting` | str | `"uniform"` | Which fingers to blame (see below) |
| `seed` | int | None | For getting the same result twice |

## Behavior

When Typogre hits a wrong key, it's one that's next to the right one on the keyboard you picked, so the mistakes look like something a person would do.

**Shift slippage** is separate. Turn on `shift_slip_rate` and you'll get bursts like "HELlo", where it held Shift too long. That happens first, and then the ordinary typos go on top.

!!! tip "Usage Tips"
    - For gentle, realistic noise, stay around `rate=0.005` to `0.01`. Higher than that and people will notice.
    - Match the keyboard to the people you're simulating. Somebody in France is making AZERTY typos.
    - Add some [Rushmore](rushmore.md) for the full "notes I took while somebody was still talking" look.

## Motor Coordination Weighting

Keyboard layout isn't the only thing that decides which typos you see. It also matters which fingers were involved. If you use the same finger twice in a row, your hand knows it did something wrong and you usually go back and fix it. If the two keys were on different hands, the mistake feels fine and slips right through.

The weights come from the [Aalto 136M Keystrokes dataset](https://userinterfaces.aalto.fi/136Mkeystrokes/).

| Mode | What it does | What you get |
|------|-------------|----------|
| `uniform` | Every neighboring key is equally likely (default) | Plain old typos |
| `wet_ink` | Same-finger mistakes get caught, cross-hand ones slip through | The typos that are still there when somebody hits send |
| `hastily_edited` | Same-finger mistakes come up most | The typos people make before they go back and fix them |

Here's what those look like on a keyboard:

- **Same finger** ("e" then "d", both left middle finger): feels wrong, usually caught.
- **Same hand** ("e" then "f"): caught less often.
- **Cross hand** ("e" then "j"): feels normal, slips through.

```python
from glitchlings import Typogre

# Every neighbor is fair game
typo = Typogre(rate=0.1)

# What survived to the final draft
typo_wet = Typogre(rate=0.1, motor_weighting="wet_ink")

# What the keyboard saw
typo_hasty = Typogre(rate=0.1, motor_weighting="hastily_edited")
```

The finger assignments are for touch typing on QWERTY, and they stay that way if you change `keyboard`.

### Citation

> Dhakal, V., Feit, A. M., Kristensson, P. O., & Oulasvirta, A. (2018). Observations on Typing from 136 Million Keystrokes. *CHI '18*. https://doi.org/10.1145/3173574.3174220

## Works Well With

[Mim1c](mim1c.md) for characters that only look right, [Scannequin](scannequin.md) if the typed page then went through a scanner, and [Rushmore](rushmore.md) for losing whole words. You can see Typogre at four different rates in the [Visual Gallery](../glitchling-gallery.md).
