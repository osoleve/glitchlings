# Integrations and DLC

Every library the glitchlings know how to climb into, with the extra to install and enough code to get started. For the longer walkthroughs, see [Pipeline Workflows](pipeline-workflows.md).

## Hugging Face Datasets (`hf` extra)

- `glitchlings.dlc.huggingface.GlitchedDataset` takes a dataset and corrupts the
  text columns you name. It won't guess.
- Reuse the seed to get the same corrupted dataset on another machine.

```python
from glitchlings.dlc.huggingface import GlitchedDataset

corrupted = GlitchedDataset(dataset, "typogre", column="text", seed=404)
```

## PyTorch (`torch` extra)

- `glitchlings.dlc.pytorch.GlitchedDataLoader` wraps a `DataLoader`.
- Give it names, instances or a gaggle. If you leave out `columns`, it works out the
  text columns from the first batch.

```python
from glitchlings.dlc.pytorch import GlitchedDataLoader

glitched = GlitchedDataLoader(loader, ["typogre", "mim1c"], seed=404)
```

## Lightning (`lightning` extra)

- `glitchlings.dlc.pytorch_lightning.GlitchedLightningDataModule` wraps a
  `LightningDataModule`. Name the text column (or columns) to corrupt.
- It corrupts all four loaders: train, val, test and predict. If you only want noisy
  evaluation, keep the original module around for training.

```python
from glitchlings.dlc.pytorch_lightning import GlitchedLightningDataModule

glitched = GlitchedLightningDataModule(datamodule, "typogre", column="text", seed=404)
```

## LangChain (`langchain` extra)

- `glitchlings.dlc.langchain.GlitchedRunnable` wraps an LCEL runnable and glitches
  its input, and its output too if you ask. The chain itself stays as it was.
- Fields are worked out from the first payload unless you pass `input_columns` or
  `output_columns`.

```python
from glitchlings.dlc.langchain import GlitchedRunnable
from glitchlings import Typogre

glitched = GlitchedRunnable(chain, Typogre(rate=0.01), glitch_output=True, seed=404)
response = glitched.invoke({"question": "Who guards the guardians?"})
```

## NVIDIA garak buffs

Use [garak](https://github.com/NVIDIA/garak) 0.18 on Python 3.11+. The
`glitchlings-garak` launcher registers one buff per built-in glitchling, then
forwards its arguments to garak. Registration lasts for the current process.
The ordinary `garak` command and installed plugin files stay unchanged.

```bash
pip install 'glitchlings[garak]'
glitchlings-garak --list_buffs --spec buffs.glitchlings
```

Add `buffs.glitchlings.Typogre` or `buffs.glitchlings.Scannequin` to an existing
`--spec`. The family selector `buffs.glitchlings` selects all ten independently.
Each buff yields one derived attempt per input. It only edits text, and only when
the last turn is from the user. Previous turns, language, attachments and garak's
source identifiers stay as they were, and a message that's nothing but an
attachment passes straight through.

You don't need a model to see what a buff does. Here's Scannequin having a go at a
local message:

```python
from garak import _plugins
from garak.attempt import Attempt, Message
from glitchlings.dlc.garak import patch_garak, unpatch_garak

patch_garak()
try:
    options = {"seed": 42, "params": {"profile": "pleias_archive", "rate": 0.05}}
    config = {"buffs": {"glitchlings": {"Scannequin": options}}}
    buff = _plugins.load_plugin("buffs.glitchlings.Scannequin", config_root=config)
    original = Attempt(prompt=Message(text="Dear friend, I received your letter."))
    (derived,) = buff.buff([original])
    print(derived.prompt.last_message().text)
finally:
    unpatch_garak()
```

The CLI takes the same options under `--buff_options`, without the outer `buffs` key:

```bash
--buff_options '{"glitchlings":{"Scannequin":{"seed":42,"params":{"profile":"pleias_archive","rate":0.05}}}}'
```

The buff's seed beats garak's `--seed`, and if neither is set you get 151. The
parameters go through a gaggle of one, so `exclude_patterns` and
`include_only_patterns` work here too.

## NVIDIA NeMo DataDesigner

- There's no extra for this one. Run `pip install glitchlings data-designer` and
  `glitchlings.dlc.nemo` will work. If you want DataDesigner to find the plugin by
  itself, install the `glitchlings-nemo` package too (from source, see
  [below](#installing-extras)).
- `GlitchlingColumnConfig` adds a corrupted text column.
- Set `source_column` to read from another column. Leave it out and the column named
  in `name` gets corrupted in place.
- The seed defaults to 151.

```python
from data_designer import DataDesignerConfigBuilder
from glitchlings.dlc.nemo import GlitchlingColumnConfig

builder = DataDesignerConfigBuilder()
builder.add_column(
    GlitchlingColumnConfig(
        name="corrupted_prompt",
        source_column="prompt",
        glitchlings=["Typogre(rate=0.02)", "Mim1c(rate=0.01)"],
        seed=404,
    )
)
```

### Just the DataFrame, please

You can skip DataDesigner entirely and corrupt a pandas DataFrame:

```python
import pandas as pd
from glitchlings.dlc.nemo import corrupt_dataframe

df = pd.DataFrame({"text": ["Hello world", "Test input"]})
result = corrupt_dataframe(df, "typogre", column="text", seed=42)
```

### Ways to name your glitchlings

Both `GlitchlingColumnConfig` and `corrupt_dataframe` take strings, or a list of them:

```python
# One glitchling, with or without parameters
glitchlings = "Typogre(rate=0.02)"

# A list of them
glitchlings = ["Typogre(rate=0.02)", "Mim1c(rate=0.01)"]

# A path to a YAML config
glitchlings = "configs/chaos.yaml"
```

`corrupt_dataframe` also takes the real objects. The column config
doesn't.

```python
from glitchlings import Auggie, Gaggle, Mim1c, Typogre

gaggle = Gaggle([Typogre(rate=0.02), Mim1c(rate=0.01)], seed=404)
auggie = Auggie(seed=404).typo(rate=0.02).confusable(rate=0.01)
```

## Tinker supervised fine-tuning (`tinker` extra)

Install `glitchlings[tinker]` on Python 3.11+. It brings the Tinker Cookbook and
PyTorch along, so it's kept out of `glitchlings[all]`.

Hand `glitched_datums` a text conversation and the model's Cookbook renderer. It
corrupts the user turns, leaves the system and assistant text alone, and gives you
back a list of Tinker training examples. If the rendered sequence runs over the token
budget or has nothing to supervise, it raises an error.

```python
from glitchlings.dlc.tinker import glitched_datums

datums = glitched_datums(
    messages, "Typogre(rate=0.02)", renderer=renderer, max_length=4096, seed=404
)
```

The dataset and loss settings are covered in [Tinker SFT](pipeline-workflows.md#tinker-sft).

## Prime Intellect (`prime` extra)

- `load_environment` wraps `verifiers.load_environment` and turns the glitchlings loose
  on the environment's text.
- `echo_chamber` takes a Hugging Face dataset, wrecks it, and asks the model to clean it
  back up.
- Its default reward takes Verifiers' named `prompt`, `completion` and `answer`
  arguments. A perfect restoration scores 1.0.
- Pass `seed=` to get the same environment every time.

## Project Gutenberg (`gutenberg` extra)

An entire library of public domain books, none of them safe.

- `GlitchenbergAPI` wraps py-gutenberg's `GutenbergAPI` and corrupts books as you fetch
  them.
- Give it names, instances or a gaggle, plus a seed.
- The title gets corrupted too. The real one is kept in `original_title`.
- `get_text()` fetches the whole book and corrupts it.

```python
from glitchlings.dlc.gutenberg import GlitchenbergAPI

api = GlitchenbergAPI("typogre", seed=42)
book = api.get_book(1342)  # Pride and Prejudice

# Access corrupted and original titles
print(book.title)           # Corrupted title
print(book.original_title)  # "Pride and Prejudice"

# Fetch and corrupt the full text content
full_text = book.get_text()
print(full_text[:100])  # First 100 chars of corrupted text
```

### Your own Gutendex

`GlitchenbergAPI` talks to the public Gutendex instance unless you say otherwise. If
you're planning to make a lot of requests, be a good neighbor and point it at your own:

```python
from glitchlings.dlc.gutenberg import DEFAULT_GUTENDEX_URL, GlitchenbergAPI

# The public instance
api = GlitchenbergAPI("typogre")

# Your own
api = GlitchenbergAPI("typogre", instance_url="https://my-gutendex.example.com")
```

### A whole shelf at once

Searches come back corrupted as well:

```python
from glitchlings.dlc.gutenberg import GlitchenbergAPI

api = GlitchenbergAPI(["typogre", "mim1c"], seed=42)

books = api.get_books_by_search("shakespeare")
for book in books:
    print(f"{book.original_title} → {book.title}")
```

## Installing extras

```bash
pip install 'glitchlings[hf]'          # datasets
pip install 'glitchlings[torch]'       # PyTorch DataLoader
pip install 'glitchlings[lightning]'   # Lightning DataModule
pip install 'glitchlings[langchain]'   # LangChain runnables
pip install 'glitchlings[prime]'       # Prime Intellect DLC
pip install 'glitchlings[tinker]'      # Tinker SFT (Python 3.11+)
pip install 'glitchlings[garak]'       # NVIDIA garak buffs (Python 3.11+)
pip install 'glitchlings[gutenberg]'   # Project Gutenberg
pip install 'glitchlings[all]'         # development and CI dependencies
```

NeMo DataDesigner doesn't have an extra. Install `data-designer` next to the glitchlings:

```bash
pip install glitchlings data-designer
```

The `glitchlings-nemo` plugin isn't on PyPI, so install that one from a checkout of the repo:

```bash
pip install -e plugins/nemo
```
