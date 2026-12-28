# Configuration files

You can keep a roster in a YAML file instead of in your code. Then you can version it, hand it to somebody else, and get the same corruption they did.

## Basic usage

From the command line:

```bash
glitchlings --config experiments/chaos.yaml "Let slip the glitchlings of war"
```

Or in Python:

```python
from glitchlings import load_attack_config, build_gaggle

config = load_attack_config("experiments/chaos.yaml")
gaggle = build_gaggle(config)
print(gaggle("Your text here"))
```

## What goes in the file

A list of `glitchlings`, and a `seed` if you want one. That's the whole format, and anything else at the top level is an error.

```yaml
# Required: who's coming
glitchlings:
  - typogre
  - mim1c

# Optional: the master seed (defaults to 151)
seed: 404
```

## Three ways to write a glitchling

### 1. Just the name

You get the defaults:

```yaml
glitchlings:
  - typogre
  - mim1c
  - rushmore
```

Case doesn't matter, so `typogre`, `Typogre` and `TYPOGRE` all get you the same one.

### 2. The name, with parameters

Write it the way you would in Python:

```yaml
glitchlings:
  - "Typogre(rate=0.05)"
  - "Rushmore(modes='delete', rate=0.02)"
  - "Mim1c(rate=0.01, classes=['LATIN', 'CYRILLIC'])"
```

It's the same syntax the CLI's `-g` flag takes. Keep the quotes around the whole thing.

### 3. A mapping

Easier to read once you have more than a couple of parameters:

```yaml
glitchlings:
  - name: Typogre
    rate: 0.04
    keyboard: DVORAK

  - name: Rushmore
    parameters:
      modes: [delete, swap]
      rate: 0.02
      unweighted: true

  - name: Zeedub
    parameters:
      rate: 0.02
      characters: ["\u200b", "\u2060"]
```

You can put the parameters right next to `name`, or nest them under `parameters`. Pick one per glitchling: if there's a `parameters` key, anything sitting next to `name` gets ignored.

## All of it at once

```yaml
# experiments/aggressive.yaml
seed: 31337

glitchlings:
  # Keyboard typos at 4%
  - name: Typogre
    rate: 0.04
    shift_slip_rate: 0.01

  # Word-level chaos
  - "Rushmore(modes=['delete', 'duplicate'], rate=0.03)"

  # Homoglyph confusion
  - name: Mim1c
    parameters:
      rate: 0.02
      classes: [LATIN, GREEK, CYRILLIC]

  # Zero-width character injection
  - name: Zeedub
    rate: 0.01

  # OCR artifacts
  - scannequin
```

## Loading in Python

`load_attack_config` gives you an `AttackConfig`, which is just the glitchlings and the seed. Pass it to `build_gaggle` and you're in business:

```python
from glitchlings import load_attack_config, build_gaggle

# Load from file path
config = load_attack_config("path/to/config.yaml")

# See what you got
print(f"Seed: {config.seed}")
print(f"Glitchlings: {[g.name for g in config.glitchlings]}")

# Make a Gaggle out of it
gaggle = build_gaggle(config)

# Same roster, different seed
gaggle_with_new_seed = build_gaggle(config, seed_override=999)
```

It also takes a file-like object, if your YAML isn't in a file:

```python
from io import StringIO
from glitchlings import load_attack_config

yaml_content = """
glitchlings:
  - typogre
seed: 123
"""

config = load_attack_config(StringIO(yaml_content))
```

## When it doesn't load

The file gets checked before anything runs (and checked again against a JSON schema, if you have `jsonschema` installed). Here's what the usual complaints mean:

| If the error says | It means |
|-------|-------|
| `is empty` or `must be a mapping` | There's nothing in the file, or the top level is a list |
| `must define 'glitchlings'` | You left out the `glitchlings` key |
| `has unsupported fields` | There's something at the top level besides `glitchlings` and `seed` |
| `glitchling #N is missing a 'name'` | A mapping without a `name` |
| `Glitchling '...' not found` | Nobody by that name works here |
| `failed to instantiate` | The glitchling is real, but one of its parameters isn't |

## Tips

- Always set a seed. A config without one still runs (you get 151), but writing it down is half the point of having a file.
- If something looks off, cut the roster down to one glitchling at a low rate and add the others back one at a time.
- Keep a few files around at different intensities, so you can find the point where your model breaks.
