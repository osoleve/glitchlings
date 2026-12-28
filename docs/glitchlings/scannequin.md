# Scannequin

*"Isn't it weird how the word 'bed' looks like a bed?"*

Scannequin reads your text the way a scanner would, which is to say badly. An `rn` turns into an `m`, an `O` turns into a `0`, and if you've ever had to clean up OCR you already know the rest. It works on the whole document at once, because a bad scan tends to be bad in the same way from top to bottom.

- **Scope**: document level (late order, but documents go before everything else).
- **Signature**: `Scannequin(rate=0.02, seed=None, preset=None, profile="default", burst_enter=0.0, burst_exit=0.3, burst_multiplier=3.0, bias_k=0, bias_beta=2.0, space_drop_rate=0.0, space_insert_rate=0.0)`.

## How a Scan Goes Bad

### Bursts (Kanungo et al., 1994)

A coffee stain doesn't ruin one letter, it ruins a patch. Scannequin models that with an HMM that has two states:

- **Clean**: errors happen at the base rate
- **Harsh**: errors happen at the base rate times `burst_multiplier`

It goes from clean to harsh with probability `burst_enter` and back again with probability `burst_exit`, so the mistakes come in clumps, like they do around a smudge or a fold.

### Document-Level Bias (UNLV-ISRI, 1995)

Pages scanned under the same conditions go wrong in the same ways. Before it starts, Scannequin picks `bias_k` confusions at random and makes them more likely by `bias_beta`. That's how you get a document where you're asking "why does it ALWAYS turn 'l' into '1'?"

### Whitespace Errors (Smith, 2007; ICDAR)

Real OCR decides where the words are before it decides what the letters are, and it can get that wrong too:

- `space_drop_rate`: how likely a space is to disappear, as in "the cat" → "thecat"
- `space_insert_rate`: how likely one is to show up uninvited, as in "together" → "to gether"

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rate` | float | 0.02 | Base probability of applying a confusion |
| `seed` | int | None | Deterministic seed |
| `preset` | str | None | A bundle of quality settings. Anything you set yourself wins. |
| `profile` | str | `"default"` | Confusion table and sampling rules. Also accepts `"pleias_print"` and `"pleias_archive"`. |
| `burst_enter` | float | 0.0 | P(clean → harsh) state transition |
| `burst_exit` | float | 0.3 | P(harsh → clean) state transition |
| `burst_multiplier` | float | 3.0 | Rate multiplier in harsh state |
| `bias_k` | int | 0 | Number of patterns to amplify per document |
| `bias_beta` | float | 2.0 | Amplification factor for biased patterns |
| `space_drop_rate` | float | 0.0 | P(delete space, merge words) |
| `space_insert_rate` | float | 0.0 | P(insert spurious space) |

## Quality Presets

You don't have to tune all of that by hand. These are based on the UNLV-ISRI test regimes (Rice et al., 1995):

| Preset | Rate | Burst Enter | Burst Exit | Multiplier | Bias K | Space Drop | Space Insert |
|--------|------|-------------|------------|------------|--------|------------|--------------|
| `clean_300dpi` | 0.01 | 0.0 | 0.3 | 3.0 | 0 | 0.0 | 0.0 |
| `newspaper` | 0.03 | 0.05 | 0.3 | 2.5 | 3 | 0.005 | 0.002 |
| `fax` | 0.06 | 0.1 | 0.2 | 3.5 | 5 | 0.02 | 0.01 |
| `photocopy_3rd_gen` | 0.08 | 0.15 | 0.15 | 4.0 | 5 | 0.03 | 0.015 |

## Usage Examples

The basics:

```python
from glitchlings import Scannequin

scan = Scannequin(rate=0.02, seed=42)
result = scan("The cat sat on the mat")
```

With a preset:

```python
fax_scan = Scannequin(preset="fax", seed=42)
result = fax_scan("Hello world, this is a test document.")
```

Same thing, if you like class methods better:

```python
fax = Scannequin.from_preset("fax", seed=42)
```

With bursts turned on:

```python
degraded = Scannequin(
    rate=0.03,
    burst_enter=0.1,
    burst_exit=0.2,
    seed=42
)
result = degraded("Some regions will have clustered errors like smudges.")
```

!!! tip "Usage Tips"
    - Start with a preset, then change what you don't like about it.
    - Bursts and bias are both off by default. Set `burst_enter` above 0 for stains and folds, and `bias_k` above 0 for a scanner that keeps making the same mistake.
    - Combine it with [Redactyl](redactyl.md) for the kind of archive that got redacted first and scanned later.

## Recognizer profiles

The default profile covers the classics:

- Character shape confusions: rn↔m, cl↔d, li↔h, vv↔w, ri↔n
- Digit/letter confusions: I↔l↔1, O↔0, B↔8, S↔5, Z↔2, G↔6
- Typographic normalization: curly quotes → ASCII, em/en dashes → hyphen

### Low-resolution print with Pleias-OCR

Use `profile="pleias_print"` when you want to know what your parser does with misread invoice
numbers, inventory codes and printed English. We counted the mistakes the
[Pleias-OCR printed recognizer](https://github.com/Pleias/pleias-ocr) made, and this profile makes
the same kinds, weighted the same way. It's only the counts: Scannequin doesn't render anything or load a
model, and it runs offline.

```python
from glitchlings import Scannequin

scan = Scannequin(profile="pleias_print", seed=137)
print(scan("Invoice I7O5-8B, batch O17L-D0, order Q5L0."))
# Invoice 17O5-8B, batch O1TL-D0, order Q5L0.
```

The profile decides **which characters change** and the preset decides **how bad the scan
is**, so you can combine them with
`Scannequin(profile="pleias_print", preset="fax")`. The same profile is available
through `Auggie().ocr(profile="pleias_print")` and `ocr_artifacts`.

With bursts and bias off, the printed profile rolls for each eligible character
separately, so even a short identifier can change. It multiplies
the base odds implied by `rate` by the ratio of each character's observed error
odds to the overall error odds for eligible characters.
At the calibration rate of `2073 / 127854` (about 1.62%), an uppercase
`O` changes about 19% of the time. Of its 232 observed substitutions, 212 were
`0`. Setting `rate=0` disables substitutions and `rate=1` changes every eligible
character with the other settings at their defaults.

It only covers one ASCII letter or digit turning into another. For merges like
`rn` → `m`, or curly quotes going straight, use the default profile. The
whitespace, burst and bias settings work with all of them.

### Calibration and limits

We rendered 361 lines of six English words from the bundled synonym list plus
an eight-character code, each in six fonts at three sizes. We reduced the type to
5–7 pixels and applied a 0.5-pixel Gaussian blur. The base Latin recognizer read
the lines on CPU with handwriting disabled. We kept 74 directed substitutions
that appeared on at least five of the 288 calibration lines and in at least two
fonts. All renderings of the other 73 lines stayed out of the counts.

| On the 73 held-out lines | Default | `pleias_print` |
|---|---:|---:|
| Observed single-character alphanumeric substitutions present in the table | 204/628 (32.5%) | 478/628 (76.1%) |
| Overlap between simulated and observed substitution distributions | 16.5% | 68.8% |

Overlap sums the smaller of the observed and simulated proportions for each
replacement pair. The simulation uses `rate=0.02` and seeds 0 through 199.
Keep in mind what that is: a measure of how well we match the mistakes in one
synthetic sample. It doesn't tell you how accurate the recognizer is, and it doesn't
tell you anything about real scans, handwriting, other scripts, or page layout.

If you want to check our work, use a development checkout with Glitchlings
installed. The reference run used Python 3.12, DejaVu 2.37 and Liberation 2.1.5
(regular Sans, Serif, and Mono faces). You only need these packages for the
calibration, so give them an environment of their own.

```bash
python -m pip install 'pleias-ocr @ git+https://github.com/Pleias/pleias-ocr@4bff5df61aafdf34a3ed0fd70b3ef19c0ef7aa6f' \
    rapidfuzz==3.14.7 pillow==13.0.0 numpy==2.5.5 opencv-python-headless==5.1.0.95 onnxruntime==1.32.0
hf download PleIAs/Pleias-OCR onnx/rec_base.onnx onnx/vocabs.json \
    --revision 1b64b7684b082493708657aab7dd6fb39103ef70 --local-dir model
python benchmarks/calibrate_scannequin.py model/onnx counts.json --compare
cmp counts.json src/glitchlings/assets/ocr_pleias_print.json
```

The script writes the counts to a file of their own. `--compare` scores the tables
that are already compiled into the extension, so if you change the bundled counts,
rebuild it first.

## Historical scans with Pleias-OCR

Use `profile="pleias_archive"` for historical English documents, printed or
handwritten. It makes one-letter mistakes like `i` → `e` and `e` → `i`, with the
odds worked out the same way as `pleias_print`. Again it's only the counts, so you
don't need the PDFs, a network connection or an OCR model.

```python
from glitchlings import Scannequin

scan = Scannequin(profile="pleias_archive", seed=52)
print(scan("Dear friend, I received your letter this morning."))
# Dear friend, I received yeur letter this morning.
```

### Data and evaluation

We used Library of Congress scans in Ai2’s
[olmOCR-mix-1025](https://huggingface.co/datasets/allenai/olmOCR-mix-1025)
(`02_loc_transcripts`, [ODC-BY 1.0](https://opendatacommons.org/licenses/by/1-0/)).
The references are human transcriptions that were cleaned up with ChatGPT, so some
of the "errors" may be somebody else's edits or typos.

From the first training shard we took up to 96 pages per collection in SHA-256
order of their archive paths. We kept English pages with at least 100 reference
characters and excluded flagged diagrams and tables. The 294 training PDFs came
from the Alan Lomax, Anna E. Dickinson, Antrim and Bernstein collections.
All 70 qualifying Gladstone evaluation pages stayed out of calibration.

Poppler rendered each page in grayscale at 2,048 pixels on its longest side.
Pleias-OCR used full-page detection, Latin recognition and automatic handwriting
routing. We collapsed whitespace and aligned the reference and recognized text
per page. Both matches and substitutions require two exact characters on each
side. We retained ASCII letter and digit substitutions observed on at least
five distinct pages across at least two collections.

The training set yielded 102 directed pairs. At `rate=1487 / 160196` (about
0.93%), the profile reproduces their observed odds among eligible positions.
The usual Scannequin default is still `rate=0.02`.

| On 70 held-out Gladstone pages | Default | `pleias_print` | `pleias_archive` |
|---|---:|---:|---:|
| Observed substitutions covered by the table | 2/655 (0.3%) | 219/655 (33.4%) | 471/655 (71.9%) |
| Overlap of simulated and observed substitution distributions | 0.3% | 8.8% | 33.3% |

We masked excluded positions with spaces and simulated the remaining text at
`rate=0.02` with seeds 0 through 199. We scored the same isolated substitutions
in both outputs. These numbers tell you which mistakes Scannequin can make and
how close it gets to their real frequencies. They leave out missed text, layout
errors and merges. One evaluation page had no eligible positions at all.

Repeated names in small capitals contributed many case errors. As a sensitivity
check, excluding all six pages from the work `mss83434504` left 426 substitutions.
The archive table covered 257 (60.3%) and the print table covered 83 (19.5%).
For codes like the ones above, stick with the print profile.

### Reproduce the PDF calibration

Use the calibration environment above with Poppler’s `pdftoppm` (26.05.0 in
the reference run). Download the full ONNX bundle and the two shards and
metadata (about 1.2 GB total). The script reads the tar files directly.

```bash
python -m pip install pyarrow==26.0.1
hf download PleIAs/Pleias-OCR --include 'onnx/*' \
    --revision 1b64b7684b082493708657aab7dd6fb39103ef70 --local-dir model
hf download allenai/olmOCR-mix-1025 --repo-type dataset \
    02_loc_transcripts_train.parquet 02_loc_transcripts_eval.parquet \
    pdf_tarballs/02_loc_transcripts_train_00000.tar.gz \
    pdf_tarballs/02_loc_transcripts_eval_00000.tar.gz \
    --revision d3c045014fac170a5af53d953a6d72071a023c60 --local-dir scans
python benchmarks/calibrate_scannequin_pdf.py model/onnx scans archive.json --compare
cmp archive.json src/glitchlings/assets/ocr_pleias_archive.json
```

## References

1. **Kolak & Resnik (2002)**: Noisy-channel OCR error modeling with parameter estimation

2. **Kanungo et al. (1994)**: "Nonlinear Local and Global Document Degradation Models"
   - [https://kanungo.com/pubs/ijist94-model.pdf](https://kanungo.com/pubs/ijist94-model.pdf)
   - Establishes blur/speckle/threshold as key degradation parameters

3. **Li, Lopresti, Nagy, Tompkins (1996)**: "Validation of Image Defect Models for Optical Character Recognition"
   - [https://sites.ecse.rpi.edu/~nagy/PDF_files/Li_Lopresti_Tompkins_PAMI96.pdf](https://sites.ecse.rpi.edu/~nagy/PDF_files/Li_Lopresti_Tompkins_PAMI96.pdf)
   - Framework for validating defect model generators

4. **Rice et al. / UNLV-ISRI Annual Tests (1995)**: Varied scanning at 200/300/400 dpi with different thresholds and fax resolutions

5. **Taghva et al.**: "Context beats Confusion"
   - [https://www.projectcomputing.com/resources/CorrectingNoisyOCR.pdf](https://www.projectcomputing.com/resources/CorrectingNoisyOCR.pdf)
   - Discusses weighted multi-character edits in OCR correction

6. **ICDAR Robust Reading Competitions**
   - [https://dl.acm.org/doi/abs/10.1007/s10032-004-0134-3](https://dl.acm.org/doi/abs/10.1007/s10032-004-0134-3)
   - Evaluates segmentation/localization as distinct failure modes

7. **Smith (2007)**: Tesseract architecture
   - Describes classic OCR pipeline (layout → connected-component analysis → segmentation → recognition)

## Works Well With

[Redactyl](redactyl.md) for the archive look, [Typogre](typogre.md) if the page was typed badly to begin with, and [Mim1c](mim1c.md) for lookalikes with worse intentions. You can see Scannequin at four different rates in the [Visual Gallery](../glitchling-gallery.md).
