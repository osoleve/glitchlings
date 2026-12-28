#

```plaintext
     .─') _                                       .─') _                  
    (  OO) )                                     ( OO ) )            
  ░██████  ░██ ░██   ░██               ░██        ░██ ░██                                 
 ░██   ░██ ░██       ░██                ░██        ░██                                     
░██        ░██ ░██░████████  ░███████   ░████████  ░██ ░██░████████   ░████████ ░███████  
░██  █████ ░██ ░██   ░██    ░██('─.░██ ░██    ░██ ░██ ░██░██    ░██ ░██.─')░██ ░██        
░██     ██ ░██ ░██   ░██    ░██( OO ) ╱░██    ░██ ░██ ░██░██    ░██ ░██(OO)░██ ░███████  
  ░██  ░███ ░██ ░██   ░██    ░██    ░██ ░██    ░██ ░██ ░██░██    ░██ ░██ o ░███      ░██ 
  ░█████░█ ░██ ░██   ░████   ░███████  ░██    ░██ ░██ ░██░██    ░██  ░█████░██ ░███████  
                                                                          ░██            
                                                                  ░███████             

                        Every language game breeds monsters.
```

![Python Versions](https://img.shields.io/pypi/pyversions/glitchlings.svg)
[![PyPI version](https://badge.fury.io/py/glitchlings.svg)](https://pypi.org/project/glitchlings/)
![Wheel](https://img.shields.io/pypi/wheel/glitchlings.svg)
![Linting and Typing](https://github.com/osoleve/glitchlings/actions/workflows/ci.yml/badge.svg)  
![Entropy Budget](https://img.shields.io/badge/entropy-lifegiving-magenta.svg)
![Chaos](https://img.shields.io/badge/chaos-friend--shaped-chartreuse.svg)
![Charm](https://img.shields.io/badge/jouissance-indefatigable-cyan.svg)  
![Lore Compliance](https://img.shields.io/badge/ISO--474--▓▓-Z--Compliant-blue.svg)

`Glitchlings` are **utilities for corrupting the text inputs to your language models in deterministic, _linguistically principled_** ways.  
Each embodies a different way that documents can be compromised in the wild.

If reinforcement learning environments are games, then `Glitchling`s are enemies to breathe new life into old challenges.

They do this by breaking surface patterns in the input while keeping the target output intact.

Some `Glitchling`s are petty nuisances. Some `Glitchling`s are eldritch horrors.  
Together, they create truly nightmarish scenarios for your language models.

After all, what good is general intelligence if it can't handle a little chaos?

-_The Curator_

## Motivation

If your model does fine on a task right up until a `Glitchling` walks in, that's a good sign it never generalized to the problem. It just got used to clean text.

It works in the other direction too: train on the kinds of messes `Glitchling`s make, and your model should generalize better.

## Quickstart

```bash
pip install -U glitchlings
```

The fastest way to get started is to ask my assistant, `Auggie`, to prepare a custom mix of glitchlings for you:

```python
from glitchlings import Auggie, SAMPLE_TEXT

auggie = (
    Auggie(seed=404)
    .typo(rate=0.015)
    .confusable(rate=0.01)
    .homophone(rate=0.02)
)

print(auggie(SAMPLE_TEXT))
```

> One morning, when Gregor Samsa woke from troubld dreams, he found himself transformed in his bed into a horible vermin. He layed on his armour-like back, and if he lifted his head a little he could see his brown belly, slightly domed and divided by arches into stiff sections. The bedding was hardly able to cover it and seemed ready to slide off any moment. His many legs, pitifully thin compared with the size of the rest of him, waved about helplessly as he looked.

**You're more than welcome to summon them directly, if you're feeling brave:**

```python
from glitchlings import Gaggle, SAMPLE_TEXT, Typogre, Mim1c, Wherewolf

gaggle = Gaggle(
    [
        Typogre(rate=0.015),
        Mim1c(rate=0.01),
        Wherewolf(rate=0.02),
    ],
    seed=404
)
```

The [Field Guide](docs/index.md) has everything else: the Python API, the CLI, and what to do when you want to let them loose in somebody else's library.

If you're fine-tuning with Thinking Machines' Tinker, install
`glitchlings[tinker]` on Python 3.11+ and try the [local SFT example](examples/tinker_sft.py).
It corrupts the user turns before rendering and leaves the assistant's answers clean.

All ten built-in glitchlings also work as [NVIDIA garak buffs](docs/integrations.md#nvidia-garak-buffs).
Install `glitchlings[garak]` on Python 3.11+ and run `glitchlings-garak --list_buffs` to see them.

## Your First Battle

Summon your chosen `Glitchling` (_or a few, if ya nasty_) and call it on your text or slot it into `Dataset.map(...)`, with a seed if you want to be able to have the same fight twice.
They're ordinary Python classes:

```python
from glitchlings import Gaggle, Typogre, Mim1c

custom_typogre = Typogre(rate=0.1)
selective_mimic = Mim1c(rate=0.05, classes=["LATIN", "GREEK"])

gaggle = Gaggle([custom_typogre, selective_mimic], seed=99)
corrupted = gaggle("We Await Silent Tristero's Empire.")
print(corrupted)
```

Calling a `Glitchling` on a `str` just calls `.corrupt(str, ...) -> str`, so as long as your glitchlings get along logically, they play nicely with one another.

Gather them into a `Gaggle` and they'll sort themselves into attack waves, based on the scope of the change they make:

1. Document
2. Paragraph
3. Sentence
4. Word
5. Character

They're horrible little gremlins, but they're not _unreasonable_.

## Command-Line Interface (CLI)

Keyboard warriors can challenge them directly with the `glitchlings` command. The [CLI reference](docs/cli.md) has all the options.

```bash
# See who comes out to play when you don't ask for anyone by name.
glitchlings --list
 
# Read the fine print.
glitchlings --help
 
# Set Typogre on a file and look at the damage.
glitchlings -g typogre --input-file documents/report.txt --diff

# Pass keyword arguments right in the name.
glitchlings -g "Typogre(rate=0.05)" "Ghouls just wanna have fun"

# Pipe text straight in.
echo "Beware LLM-written flavor-text" | glitchlings -g mim1c

# Get an Attack summary with metrics and token counts.
glitchlings --attack --sample

# Get the full Attack report, with the tokens and token IDs too.
glitchlings --report --sample
```

## Configuration Files

You can keep a roster in a plain YAML file, so your experiments live in version control and you don't have to touch any code to change one. The [configuration guide](docs/configuration.md) covers the format.

```bash
# Load a roster from a YAML attack configuration.
glitchlings --config experiments/chaos.yaml "Let slips the glitchlings of war"
```

```yaml
# experiments/chaos.yaml
seed: 31337
glitchlings:
  - name: Typogre
    rate: 0.04
  - "Rushmore(rate=0.12, unweighted=True)"
  - name: Zeedub
    parameters:
      rate: 0.02
      characters: ["\u200b", "\u2060"]
```

## Attack on Token

Want to know how much damage you did? The [`Attack` helper](docs/attack.md) corrupts your text, tokenizes the before and the after, and scores the difference. It takes strings, plain `list[str]` batches and chat transcripts, and `result.summary()` prints something you can read. If you've got more than one tokenizer to worry about, `compare_tokenizers(...)` runs them all against the same corruption.

## Development

If you want to hack on new glitchlings, the [development guide](docs/development.md) covers editable installs, the tests, and rebuilding the Rust side.

## Starter 'lings

For maintainability reasons, all `Glitchling` have consented to be given nicknames once they're in your care. See the [Monster Manual](docs/monster-manual.md) for a complete bestiary.

### Typogre

_What a nice word, would be a shame if something happened to it._

> _**Fatfinger.**_ Typogre introduces character-level errors (duplicating, dropping, adding, or swapping) based on the layout of a keyboard (QWERTY by default, with Dvorak and Colemak variants built-in).
>
> It also knows which finger you were using. **Motor coordination weighting** comes from the Aalto 136M Keystrokes dataset: `motor_weighting="wet_ink"` gives you the typos people don't catch (switching hands lets them slip through), and `motor_weighting="hastily_edited"` gives you the ones they make before they go back and fix them.

### Mim1c

_Wait, was that...?_

> _**Confusion.**_ Mim1c replaces non-space characters with Unicode Confusables, characters that are distinct but would not usually confuse a human reader.
>
> **Substitution Modes:**
> - `single_script` (safest): Only same-script confusables (Latin→Latin variants)
> - `mixed_script` (default): Allow cross-script substitutions (Latin↔Cyrillic↔Greek)
> - `compatibility`: Include fullwidth, math alphanumerics, enclosed forms
> - `aggressive`: All confusable types combined
>
> **Locality Control:** Stops after 3 substitutions in a row by default, so your text doesn't come out looking like a ransom note. Set `max_consecutive=0` if you want the ransom note.
>
> **Script Affinity:** In `mixed_script` mode, the scripts that look more alike get picked more often (Latin↔Cyrillic: 0.9, Latin↔Greek: 0.8).

### Hokey

_She's soooooo coooool!_

> _**Passionista.**_ Hokey gets a little excited and streeeeetches words for emphasis.
>
> _Apocryphal Glitchling contributed by Chloé Nunes_

### Scannequin

_How can a computer need reading glasses?_

> _**OCArtifacts.**_ Scannequin mimics optical character recognition errors by swapping visually similar character sequences (like rn↔m, cl↔d, O↔0, l/I/1).

If you're after low-resolution print, [`Scannequin(profile="pleias_print")`](docs/glitchlings/scannequin.md#low-resolution-print-with-pleias-ocr) makes the same kinds of mistakes Pleias-OCR made when we measured it, like `I` → `1` and `7` → `T`. For historical scans, [`profile="pleias_archive"`](docs/glitchlings/scannequin.md#historical-scans-with-pleias-ocr) does the same with Library of Congress PDFs. Both run offline, with no model to download.

### Zeedub

_Watch your step around here._

> _**Invisible Ink.**_ Zeedub slips zero-width codepoints between non-space character pairs, forcing models to reason about text whose visible form masks hidden glyphs.
>
> **Placement Modes:**
> - `random` (default): Insert between any adjacent non-whitespace characters
> - `grapheme_boundary`: Only insert at grapheme cluster boundaries (safer for rendering)
> - `script_aware`: ZWJ/ZWNJ only where linguistically meaningful (Arabic, Indic scripts, emoji)
>
> **Visibility Modes:**
> - `glyphless` (default): True invisibles only (ZWSP, ZWNJ, ZWJ, WJ, CGJ, BOM)
> - `with_joiners`: Adds variation selectors VS1–VS16
> - `semi_visible`: Adds hair space, thin space, narrow NBSP
>
> **Safety:** Stops after 4 insertions in a row by default, because long runs of invisible characters do ugly things to text renderers. Set `max_consecutive=0` to take the guard rail off.

### Wherewolf

_Did you hear what I heard?_

> _**Echo Chamber.**_ Wherewolf swaps words with curated homophones so the text still sounds right while the spelling drifts. It keeps the original casing, so nothing gives it away but the word itself.

### Jargoyle

_Uh oh. The worst person you know just bought a thesaurus._

> _**Sesquipedalianism.**_ Jargoyle insufferably replaces words with synonyms at random, without regard for connotational or denotational differences.

### Pedant

_Learned that 'me' is wrong and now overcorrects everywhere._

> _**Hypercorrection.**_ Pedant "fixes" your grammar. Hand it an evolution stone and it'll overcorrect your pronouns, unsplit your infinitives, bring back archaic ligatures, curl your quotes, or insist on the serial comma.

### Rushmore

_I accidentally an entire word._

> _**Tactical Scrambler.**_ Rushmore randomly drops, duplicates, or swaps words in the text to simulate hasty writing, editing mistakes, or transmission errors.

### Redactyl

_Oops, that was my black highlighter._

> _**FOIA Reply.**_ Redactyl obscures random words in your document like an NSA analyst with a bad sense of humor.

## Apocrypha

Cave paintings and oral tradition contain many depictions of strange, otherworldly `Glitchling`s.  
These _Apocryphal `Glitchling`_ are said to possess unique abilities or behaviors.  
If you encounter one of these elusive beings, please document your findings and share them with _The Curator_.

### Ensuring Reproducible Corruption

Every `Glitchling` should own its own independent `random.Random` instance. That means:

- Nobody calls `random.seed(...)`, so Python's global RNG is left alone.
- Give a `Glitchling` a `seed` when you construct it (or when you `summon(...)`) and you can reproduce whatever it does.
- Run a `Gaggle` again with the same master seed and the same input text (_and same external data!_) and you get exactly the same mess.
- Corruption functions take an `rng` parameter, so all the randomness comes in through one door and you can test it.

One gotcha: most lone `Glitchling`s move their RNG along every time you call them, so the second call won't match the first. Call `reset_rng()` to start over, or put them in a `Gaggle`, which gives you the same answer every time.

#### At Wits' End?

If you're adding a new glitchling and can't seem to make it deterministic, here's where I'd look:

1. Direct calls to `random.choice` or `random.shuffle`, or anything that leans on the order of a `set(...)`, instead of going through the provided `rng`.
2. Collections that get shuffled or sampled without being sorted first.
3. Edits that change the length of the text while you're still picking indices from it. Pick them from something stable, like the original.
4. Sorts without enough keys to break ties.

## References

None of this came out of nowhere. Here's the research the glitchlings are built on:

- **Aalto 136M Keystrokes Dataset**: The motor coordination weights Typogre uses to pick its typos:
  > Dhakal, V., Feit, A. M., Kristensson, P. O., & Oulasvirta, A. (2018). Observations on Typing from 136 Million Keystrokes. *Proceedings of the 2018 CHI Conference on Human Factors in Computing Systems (CHI '18)*, Article 646. https://doi.org/10.1145/3173574.3174220

- **Expressive Lengthening Research**: How Hokey decides which words to stretch, and where:
  > Brody, S., & Diakopoulos, N. (2011). Cooooooooooooooollllllllllllll!!!!!!!!!!!!!!: Using Word Lengthening to Detect Sentiment in Microtext. *Proceedings of the 2011 Conference on Empirical Methods in Natural Language Processing (EMNLP '11)*, 562–570. https://aclanthology.org/D11-1052

  > Gray, B., Bruxvoort, C., Beigman Klebanov, B., & Leong, B. (2020). Expressive Lengthening in Social Media. *Proceedings of the 12th Language Resources and Evaluation Conference (LREC 2020)*, 4517–4523. https://aclanthology.org/2020.lrec-1.556

- **OCR Degradation Modeling**: Where Scannequin's document-level corruption, error bursts and segmentation failures come from:
  > Kanungo, T., Haralick, R. M., & Phillips, I. (1994). Nonlinear Local and Global Document Degradation Models. *International Journal of Imaging Systems and Technology*, 5(3), 220–230. https://doi.org/10.1002/ima.1850050305

  > Li, Y., Lopresti, D., Nagy, G., & Tompkins, A. (1996). Validation of Image Defect Models for Optical Character Recognition. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 18(2), 99–107. https://doi.org/10.1109/34.481540

  > Kolak, O., & Resnik, P. (2002). OCR Error Correction Using a Noisy Channel Model. *Proceedings of the Second International Conference on Human Language Technology Research (HLT '02)*, 257–262. https://dl.acm.org/doi/10.5555/1289189.1289227

- **OCR Evaluation Methodology**: The benchmarks behind Scannequin's quality presets:
  > Rice, S. V., Jenkins, F. R., & Nartker, T. A. (1995). The Fourth Annual Test of OCR Accuracy. Technical Report 95-04, Information Science Research Institute, University of Nevada, Las Vegas. https://tesseract-ocr.github.io/docs/AT-1995.pdf

  > Lucas, S. M., Panaretos, A., Sosa, L., Tang, A., Wong, S., & Young, R. (2005). ICDAR 2003 Robust Reading Competitions: Entries, Results, and Future Directions. *International Journal on Document Analysis and Recognition*, 7(2–3), 105–122. https://doi.org/10.1007/s10032-004-0134-3

- **Unicode Text Segmentation**: The grapheme cluster rules behind Zeedub's `grapheme_boundary` placement mode:
  > The Unicode Consortium. (2024). Unicode Standard Annex #29: Unicode Text Segmentation. https://www.unicode.org/reports/tr29/

- **Unicode Security Considerations**: How Zeedub sorts characters by visibility, and why `max_consecutive` exists:
  > The Unicode Consortium. (2014). Unicode Technical Report #36: Unicode Security Considerations. https://www.unicode.org/reports/tr36/

- **Unicode Confusables**: The confusable character mappings Mim1c works from:
  > The Unicode Consortium. (2024). Unicode Technical Standard #39: Unicode Security Mechanisms. https://www.unicode.org/reports/tr39/

  > The Unicode Consortium. (2024). Confusables Data File. https://www.unicode.org/Public/security/latest/confusables.txt

- **Hypercorrection Research**: Why people say "between you and I", and why Pedant does too:
  > Collins, P. (2022). Hypercorrection in English: an intervarietal corpus-based study. *English Language & Linguistics*, 26(2), 279–305. https://doi.org/10.1017/S1360674321000101

  > Labov, W. (1966). Hypercorrection by the Lower Middle Class as a Factor in Linguistic Change. *Sociolinguistic Patterns*, 122–142. University of Pennsylvania Press.

  > Angermeyer, P. S., & Singler, J. V. (2003). The case for politeness: Pronoun variation in co-ordinate NPs in object position in English. *Language Variation and Change*, 15(2), 171–209. https://doi.org/10.1017/S0954394503152027
