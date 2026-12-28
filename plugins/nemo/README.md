# glitchlings-nemo

The [Glitchlings](https://github.com/osoleve/glitchlings), let loose in NVIDIA NeMo DataDesigner. This plugin adds a column type that takes the text in one column and hands it back worse.

## Installation

It isn't on PyPI, so install it from a clone of the main repo:

```bash
git clone https://github.com/osoleve/glitchlings.git
cd glitchlings/plugins/nemo
pip install -e .
```

That pulls in `glitchlings` and `data-designer` too.

## Usage

DataDesigner finds the plugin by itself once it's installed:

```python
from data_designer import DataDesigner, DataDesignerConfigBuilder
from glitchlings_nemo import GlitchlingColumnConfig

builder = DataDesignerConfigBuilder()

# Add a corrupted copy of the "prompt" column
builder.add_column(
    GlitchlingColumnConfig(
        name="corrupted_prompt",
        source_column="prompt",
        glitchlings=["Typogre(rate=0.02)", "Mim1c(rate=0.01)"],
        seed=404,
    )
)

# Build and run
config = builder.build()
designer = DataDesigner(config)
result = designer.run()
```

## Configuration options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `str` | required | The column to write |
| `glitchlings` | `str \| list[str]` | `"typogre"` | Who you're letting in |
| `source_column` | `str \| None` | `None` | The column to read. If you leave it out, `name` gets corrupted in place |
| `seed` | `int \| None` | `None` | Same seed, same corruption. `None` means 151 |

## Naming your glitchlings

`glitchlings` takes a few different things:

```python
# One of them, by name
glitchlings="typogre"

# With parameters
glitchlings="Typogre(rate=0.02)"

# Several of them
glitchlings=["Typogre(rate=0.02)", "Mim1c(rate=0.01)", "Wherewolf(rate=0.03)"]

# A path to a YAML config
glitchlings="configs/chaos.yaml"
```

A list doesn't run in the order you wrote it. The gaggle sorts out its own turn order, working from the biggest changes down to single characters.

## Who's available

| Name | What it does |
|------|-------------|
| `Typogre` | Hits the key next to the one it wanted |
| `Mim1c` | Swaps characters for lookalikes |
| `Wherewolf` | Swaps words for ones that sound the same |
| `Hokey` | Streeeetches words |
| `Jargoyle` | Swaps words for synonyms, or for jargon |
| `Rushmore` | Drops, doubles and swaps words |
| `Redactyl` | Blacks words out |
| `Scannequin` | Makes OCR mistakes |
| `Zeedub` | Hides zero-width characters in your text |
| `Pedant` | Corrects your grammar, whether it was wrong or not |

The [main repo](https://github.com/osoleve/glitchlings) has a full page on each of them.

## License

Apache-2.0
