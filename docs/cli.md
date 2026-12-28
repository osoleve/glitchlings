# Command Line Interface

Everything the `glitchlings` command can do. You can send text through one glitchling or a whole
roster, load a roster from a [YAML file](configuration.md), or get [Attack](attack.md) metrics
back instead of the text.

`docs/build_cli_reference.py` writes this page, so change the script and run it again if you want
to change what's here.

## Quick commands

```bash
# See who gets sent out by default.
glitchlings --list

# Set Typogre on a whole file and look at the diff.
glitchlings -g typogre --input-file documents/report.txt --diff

# Pass keyword arguments right in the name.
glitchlings -g "Typogre(rate=0.05)" "Ghouls just wanna have fun"

# Pipe text through Mim1c.
echo "Beware LLM-written flavor-text" | glitchlings -g mim1c
```

## The default pair

If you don't pick anyone with `-g`, these are the ones you get:

```text
   Typogre — scope: Character, order: early
Scannequin — scope: Document, order: late
```

The rest have to be asked for by name. The [Bestiary](monster-manual.md) has all ten.

## Options

```text
usage: glitchlings [-h] [-g SPEC] [-s SEED] [-i INPUT_FILE] [-o OUTPUT_FILE]
                   [--sample] [--diff] [--list] [-c CONFIG] [--attack]
                   [--report] [-f {json,yaml,yml}] [-t TOKENIZER]
                   [text ...]

Summon glitchlings to corrupt text. Provide input text as an argument, via
--input-file, or pipe it on stdin.

positional arguments:
  text                  Text to corrupt. If omitted, stdin is used or --sample
                        provides fallback text.

options:
  -h, --help            show this help message and exit
  -g SPEC, --glitchling SPEC
                        Glitchling to apply, optionally with parameters like
                        Typogre(rate=0.05). Repeat for multiples; defaults to
                        all built-ins.
  -s SEED, --seed SEED  Seed controlling deterministic corruption order
                        (default: 151).
  -i INPUT_FILE, --input-file INPUT_FILE
                        Read input text from a file instead of the command
                        line argument.
  -o OUTPUT_FILE, --output-file OUTPUT_FILE
                        Write output to a file instead of stdout.
  --sample              Use the included SAMPLE_TEXT when no other input is
                        provided.
  --diff                Show a unified diff between the original and corrupted
                        text.
  --list                List available glitchlings and exit.
  -c CONFIG, --config CONFIG
                        Load glitchlings from a YAML configuration file.
  --attack              Output an Attack summary. Includes metrics and counts
                        without full token lists.
  --report              Output a full Attack report. Includes tokens, token
                        IDs, metrics, and counts.
  -f {json,yaml,yml}, --format {json,yaml,yml}
                        Output format for --attack or --report (default:
                        json).
  -t TOKENIZER, --tokenizer TOKENIZER
...
```
