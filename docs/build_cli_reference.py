"""Regenerate the CLI reference page so it mirrors the live contract."""

from __future__ import annotations

import os
import subprocess
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI_DOC = ROOT / "docs" / "cli.md"
HELP_PREVIEW_LINES = 40


def run_cli(command: list[str]) -> str:
    """Execute a CLI command and return its stdout, stripped of trailing space."""
    import sys

    env = os.environ.copy()
    env["COLUMNS"] = "80"

    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env=env,
    )
    if result.returncode != 0:
        print(f"Command {command} failed with exit code {result.returncode}:", file=sys.stderr)
        print(result.stdout, file=sys.stderr)
        result.check_returncode()
    return result.stdout.rstrip()


def _build_help_preview(help_output: str) -> str:
    """Truncate the CLI help text for a concise preview block."""

    help_lines = help_output.splitlines()
    if help_lines:
        help_lines[0] = help_lines[0].replace("__main__.py", "glitchlings")

    preview = "\n".join(help_lines[:HELP_PREVIEW_LINES]).rstrip()
    if len(help_lines) > HELP_PREVIEW_LINES:
        preview += "\n..."
    return preview


def build_cli_reference() -> str:
    """Construct the Markdown for the CLI reference page."""

    glitchling_list = run_cli(["glitchlings", "--list"])
    help_preview = _build_help_preview(run_cli(["glitchlings", "--help"]))
    quickstart = """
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
""".strip()

    return textwrap.dedent(
        f"""\
# Command Line Interface

Everything the `glitchlings` command can do. You can send text through one glitchling or a whole
roster, load a roster from a [YAML file](configuration.md), or get [Attack](attack.md) metrics
back instead of the text.

`docs/build_cli_reference.py` writes this page, so change the script and run it again if you want
to change what's here.

## Quick commands

{quickstart}

## The default pair

If you don't pick anyone with `-g`, these are the ones you get:

```text
{glitchling_list}
```

The rest have to be asked for by name. The [Bestiary](monster-manual.md) has all ten.

## Options

```text
{help_preview}
```
"""
    )


def main() -> None:
    CLI_DOC.write_text(build_cli_reference(), encoding="utf-8")


if __name__ == "__main__":
    main()
