# Working on the glitchlings

So you want to breed your own, or fix one of mine. This page covers getting set up, running the checks, and dealing with the Rust engine that does all the actual corrupting. If it disagrees with something you read elsewhere in the repo, believe this one.

## Prerequisites

- Python 3.10+
- `pip` and whatever you like for virtual environments (I'm using `python -m venv` below)
- A Rust toolchain, from `rustup` or your system's packages. `setuptools-rust` compiles the extension for you during the install
- [`uv`](https://docs.astral.sh/uv/), if you want to build the release packages

## Install the project

1. Clone the repo and make an environment for it:

   ```bash
   git clone https://github.com/osoleve/glitchlings.git
   cd glitchlings
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install the package in editable mode, along with the development tools:

   ```bash
   pip install -e .[dev]
   ```

   Working on an integration? Add its extra too, like `pip install -e .[dev,prime]` for Prime Intellect. CI installs `.[all]`.

3. Install the git hooks, so formatting, linting and type checks run when you commit:

   ```bash
   pre-commit install
   ```

## Run the test suite

From the root of the repo:

```bash
pytest
```

That covers determinism, the integrations and the compiled engine. How the tests are laid out, and which helpers already exist, is in the [test suite README](https://github.com/osoleve/glitchlings/blob/main/tests/README.md).

## Automated checks

CI runs these on every pull request, so save yourself the round trip:

```bash
ruff check src
ruff format --check src
python -m mypy src
pytest
```

It also runs clippy over the Rust code (from `rust/zoo`) and builds these docs in strict mode, which fails on a broken link:

```bash
cargo clippy --all-targets -- -D warnings
mkdocs build --strict
```

## Rebuilding things

**The Rust extension.** If you've touched anything under `rust/zoo/`, your editable install is still running the old engine. Install it again to compile the new one:

```bash
pip install -e .[dev]
```

`uv build` makes the release packages in `dist/`, and it's a good way to check that a clean build still works. It doesn't update your editable install.

**The CLI reference.** From an editable install, run either command to refresh `docs/cli.md` from the CLI's help. To change the page, edit `docs/build_cli_reference.py`.

```bash
glitchlings-refresh-docs
python -m glitchlings.dev.docs
```

**The Monster Manual and the gallery.** Both commands report that they skip these hand-edited pages. Edit them directly. Running `docs/build_monster_manual.py` or `docs/build_glitchling_gallery.py` yourself will overwrite those edits.

## Pattern masking

Some text needs to survive. Every glitchling takes two parameters that say what it's allowed to touch.

### `exclude_patterns`

A list of regex patterns for text that's off limits. Anything they match goes through untouched.

```python
from glitchlings import Typogre

# Leave the HTML tags alone, corrupt everything else
typo = Typogre(rate=0.1, exclude_patterns=[r"<[^>]+>"])
typo("<h1>Welcome</h1> to the show!")
# something like "<h1>Welcoem</h1> to teh shwo!"

# Keep your Markdown code blocks working
from glitchlings import Gaggle, Mim1c, Rushmore

gaggle = Gaggle(
    [Mim1c(rate=0.02), Rushmore(rate=0.01)],
    seed=404,
    exclude_patterns=[r"```[\s\S]*?```", r"`[^`]+`"],
)
```

### `include_only_patterns`

The same thing the other way around. Only the text these patterns match can be corrupted, and everything else is off limits.

```python
from glitchlings import Typogre

# Only corrupt text inside backticks
typo = Typogre(rate=0.5, include_only_patterns=[r"`[^`]+`"])
typo("Run `echo hello` to test")
# something like "Run `ecoh helo` to test"
```

### Gaggle-level patterns

Set patterns on a `Gaggle` and everyone in it has to follow them, on top of any patterns they brought themselves:

```python
from glitchlings import Gaggle, Typogre, Mim1c

# Nobody touches the system tags
gaggle = Gaggle(
    [Typogre(rate=0.02), Mim1c(rate=0.01)],
    seed=404,
    exclude_patterns=[r"<system>.*?</system>"],
)
```

### CLI usage

Put the patterns in the glitchling's own spec:

```bash
glitchlings -g "Typogre(rate=0.1, exclude_patterns=['<[^>]+>'])" "<b>Bold</b> text"
```

## Functional purity, or where the checks go

The code is split into **pure** modules (same input, same output, no side effects) and **impure** ones (files, globals, the Rust engine). All the defensive checks live at the edges, where input arrives. Past that point the code trusts what it's given.

This makes things easier to test and to read. It's also there because AI coding agents will add a `None` check to anything that holds still.

### What counts as pure

Pure functions:

- Give the same output for the same inputs
- Don't do IO, log anything or change any outside state
- Don't touch RNG objects. If they need randomness, they're handed values that were already drawn

### What counts as impure

- File IO, like loading configuration or reading and writing caches
- Calls into Rust through `get_rust_operation()`
- Creating or seeding a `random.Random`
- Importing optional dependencies (the loaders in `compat/loaders.py`)
- Reading global state, like `get_config()` and cached singletons

### Which modules are which

| Module | Type | Purpose |
|--------|------|---------|
| `zoo/validation.py` | Pure | Checks at the boundary, rate clamping, parameter normalization |
| `zoo/transforms.py` | Pure | Text tokenization, keyboard processing, string diffs, word splitting |
| `zoo/rng.py` | Pure | Working out seeds and deriving new ones from them |
| `zoo/core_planning.py` | Pure | Planning what a gaggle is going to do |
| `compat/types.py` | Pure | Types for optional dependency loading |
| `conf/types.py` | Pure | Configuration dataclasses (RuntimeConfig, AttackConfig) |
| `constants.py` | Pure | Default values and constants |
| `attack/core_planning.py` | Pure | Planning an attack run |
| `attack/encode.py` | Pure | Tokenization helpers |
| `attack/metrics_dispatch.py` | Pure | Sending metrics to the right place |
| `internal/rust.py` | Impure | Loads the Rust extension |
| `internal/rust_ffi.py` | Impure | Wrappers around the Rust operations. Use these |
| `compat/loaders.py` | Impure | Loads optional dependencies when they're needed |
| `conf/loaders.py` | Impure | Reads and caches configuration, builds gaggles from it |

### Check once, at the door

Checks belong where untrusted input comes in:

- The CLI's argument parsing (`main.py`)
- The public API (`Glitchling.__init__`, `Attack.__init__`)
- The configuration loaders (`conf/`)

Past the door, functions should trust what they're handed. In there, please don't:

- Check for `None` on a required parameter
- Check a type that's already been checked
- Wrap a trusted call in `try/except`, just in case

### What that looks like

```python
# In validation.py (boundary layer)
def validate_rate(rate: float | None) -> float:
    if rate is None:
        raise ValueError("rate cannot be None")
    if not isinstance(rate, (int, float)):
        raise TypeError("rate must be numeric")
    if math.isnan(rate):
        return 0.0
    return max(0.0, min(1.0, float(rate)))

# In typogre.py (uses boundary layer, trusts result)
def fatfinger(text: str, rate: float, ...) -> str:
    # rate has already been checked, so just use it
    return keyboard_typo_rust(
        text,
        rate,
        layout,
        seed,
        shift_slip_rate=slip_rate,
        shift_slip_exit_rate=slip_exit_rate,
        shift_map=shift_map,
    )
```

### What it shouldn't look like

```python
# Please don't
def some_pure_transform(text: str, rate: float) -> str:
    # All of this was already checked at the door
    if rate is None:
        raise ValueError("rate cannot be None")
    if not isinstance(rate, (int, float)):
        raise TypeError("rate must be numeric")
    if math.isnan(rate):
        rate = 0.0
    # ... actual logic
```

### Import rules

A pure module can only import the standard library and other pure modules. That rules out `glitchlings.internal`, `glitchlings.compat.loaders`, `glitchlings.conf.loaders` and anything else that does something when it's imported.

If you only need an import for a type hint, put it behind a guard:

```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from glitchlings.zoo.core import Glitchling
```

### Keeping everyone honest

There's a test for all this:

```bash
pytest tests/core/test_purity_architecture.py -v
```

It keeps a list of the pure modules and fails if one of them imports something it shouldn't. If you add a pure module, give it a docstring and add it to the list.

### If you're an AI agent

Hello! Before you add a check, find the file in the table above. If it's a pure module, trust your inputs. If it's a boundary, check everything once and do it properly.
