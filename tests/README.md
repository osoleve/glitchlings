# The test suite

Glitchlings break text on purpose, which makes it annoyingly hard to tell when one of them is broken. That's what's in here.

## Where things are

```
tests/
├── attack/              # Attack, metrics and tokenizers
├── cli/                 # The command line and config files
├── core/                # Glitchlings, gaggles, determinism, module purity
├── dlc/                 # The integrations, mostly against stubs
├── docs/                # The scripts that build the docs
├── integration/         # Masking, datasets, and the integrations for real
├── util/                # Keyboards, assets and other small stuff
├── zoo/                 # Individual glitchlings
├── fixtures/
│   ├── glitchlings.py   # fresh_glitchling and sample_text
│   └── mocks.py         # Stand-ins for optional dependencies
├── helpers/
│   ├── assertions.py    # assert_deterministic
│   └── health_report.py # A report on the state of the tests themselves
├── conftest.py
└── test_ffi_fuzzing.py  # Throwing garbage at the Rust boundary
```

The Rust code has its own tests, in the source files under `rust/zoo/src` and in `rust/zoo/tests`.

## Running them

You need the package installed first, so that the Rust extension exists. The [development guide](../docs/development.md) covers that part.

```bash
# Everything
pytest

# One directory
pytest tests/core/ -v

# One test
pytest tests/core/test_hokey.py -k deterministic
```

Coverage is on by default, and you'll find the HTML report in `htmlcov/`. Hypothesis runs with a fixed seed, so if something fails once it should fail again.

If a test needs an optional dependency you don't have, like `datasets` or `verifiers`, it gets skipped.

`conftest.py` registers a few markers (`slow`, `integration`, `unit`, `requires_rust`, `requires_datasets`, `requires_torch`), but nothing uses them yet, so filtering with `-m` won't get you anywhere. Go by directory.

## Writing one

### Getting a glitchling

`fresh_glitchling` gives you your own copy of any built-in glitchling, so you can mess with its parameters without ruining it for the next test:

```python
def test_typogre_does_something(fresh_glitchling, sample_text):
    glitch = fresh_glitchling("typogre")
    glitch.set_param("rate", 0.1)
    assert glitch(sample_text) != sample_text
```

`sample_text` is the same `SAMPLE_TEXT` the library ships with. Both fixtures are available everywhere without an import.

### Checking that it's deterministic

If you only write one test for a new glitchling, make it this one:

```python
from tests.helpers.assertions import assert_deterministic


def test_typogre_is_deterministic(fresh_glitchling, sample_text):
    glitch = fresh_glitchling("typogre")
    glitch.set_param("rate", 0.05)
    assert_deterministic(glitch, sample_text, seed=42)
```

It resets the seed, runs the glitchling, does both again, and fails if the two outputs don't match.

### Testing without PyTorch

`torch_stub` pretends to be just enough of PyTorch to give you a `DataLoader`. It's available to anything in `tests/dlc/`:

```python
def test_with_a_fake_loader(torch_stub):
    DataLoader = torch_stub
    dataset = [1, 2, 3]
    assert list(DataLoader(dataset)) == dataset
```

### Testing the CLI

Parse the arguments, run it, and read what it printed:

```python
from glitchlings.main import build_parser, run_cli


def test_list(capsys):
    parser = build_parser()
    args = parser.parse_args(["--list"])
    assert run_cli(args, parser) == 0
    assert "Typogre" in capsys.readouterr().out
```

## House rules

1. Look in `fixtures/` and `helpers/` before you write a helper. If you end up needing the same one twice, put it there.
2. Give each test a docstring that says what it's checking.
3. Pin down exact output only when the exact output is the point. Otherwise check the thing you care about, like the length or which words survived.
