# Scannequin

Scannequin introduces OCR-inspired transcription mistakes to emulate noisy document scans. It operates at **document level** to enable document-wide consistency in error patterns.

- **Scope**: document level (late order).
- **Signature**: `Scannequin(rate=0.02, seed=None, preset=None, profile="default", burst_enter=0.0, burst_exit=0.3, burst_multiplier=3.0, bias_k=0, bias_beta=2.0, space_drop_rate=0.0, space_insert_rate=0.0)`.

## Features

### Burst Model (Kanungo et al., 1994)

Real document defects are spatially correlated - a coffee stain or fold affects a region, not individual characters. Scannequin uses an HMM with two states:

- **Clean state**: Base error rate applies
- **Harsh state**: Error rate multiplied by `burst_multiplier`

Transition probabilities: `P(clean→harsh) = burst_enter`, `P(harsh→clean) = burst_exit`

This produces "bad scan patches" - runs of degraded text that simulate smudges or folds.

### Document-Level Bias (UNLV-ISRI, 1995)

Documents scanned under the same conditions exhibit consistent error profiles. At document start, K confusion patterns are randomly selected and amplified by `bias_beta`. This creates the "why does it always turn 'l' into '1' in this document" consistency.

### Whitespace Errors (Smith, 2007; ICDAR)

Models OCR segmentation failures that cause word merges/splits. These happen before character recognition in the real OCR pipeline:

- `space_drop_rate`: Probability of deleting a space (merging words): "the cat" → "thecat"
- `space_insert_rate`: Probability of inserting a spurious space: "together" → "to gether"

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rate` | float | 0.02 | Base probability of applying a confusion |
| `seed` | int | None | Deterministic seed |
| `preset` | str | None | Quality settings. Explicit parameters take precedence. |
| `profile` | str | `"default"` | Confusion table and sampling rules. Also accepts `"pleias_print"` and `"pleias_archive"`. |
| `burst_enter` | float | 0.0 | P(clean → harsh) state transition |
| `burst_exit` | float | 0.3 | P(harsh → clean) state transition |
| `burst_multiplier` | float | 3.0 | Rate multiplier in harsh state |
| `bias_k` | int | 0 | Number of patterns to amplify per document |
| `bias_beta` | float | 2.0 | Amplification factor for biased patterns |
| `space_drop_rate` | float | 0.0 | P(delete space, merge words) |
| `space_insert_rate` | float | 0.0 | P(insert spurious space) |

## Quality Presets

Based on UNLV-ISRI test regimes (Rice et al., 1995):

| Preset | Rate | Burst Enter | Burst Exit | Multiplier | Bias K | Space Drop | Space Insert |
|--------|------|-------------|------------|------------|--------|------------|--------------|
| `clean_300dpi` | 0.01 | 0.0 | 0.3 | 3.0 | 0 | 0.0 | 0.0 |
| `newspaper` | 0.03 | 0.05 | 0.3 | 2.5 | 3 | 0.005 | 0.002 |
| `fax` | 0.06 | 0.1 | 0.2 | 3.5 | 5 | 0.02 | 0.01 |
| `photocopy_3rd_gen` | 0.08 | 0.15 | 0.15 | 4.0 | 5 | 0.03 | 0.015 |

## Usage Examples

Basic usage with default parameters:

```python
from glitchlings import Scannequin

scan = Scannequin(rate=0.02, seed=42)
result = scan("The cat sat on the mat")
```

Using a quality preset:

```python
fax_scan = Scannequin(preset="fax", seed=42)
result = fax_scan("Hello world, this is a test document.")
```

Using the class method for presets:

```python
fax = Scannequin.from_preset("fax", seed=42)
```

Enabling burst mode for realistic degradation:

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
    - Use presets for quick configuration based on real-world scenarios.
    - Enable `burst_enter > 0` for spatially correlated errors (simulates physical defects).
    - Set `bias_k > 0` for consistent error patterns within a document.
    - Use `space_drop_rate` and `space_insert_rate` to simulate segmentation failures.
    - Combine with Redactyl to mimic heavily redacted, poorly scanned archives.

## Recognizer profiles

The default profile keeps the original seeded behavior and includes these confusions.

- Character shape confusions: rn↔m, cl↔d, li↔h, vv↔w, ri↔n
- Digit/letter confusions: I↔l↔1, O↔0, B↔8, S↔5, Z↔2, G↔6
- Typographic normalization: curly quotes → ASCII, em/en dashes → hyphen

### Low-resolution print with Pleias-OCR

Use `profile="pleias_print"` to test how a parser handles misread invoice numbers,
inventory codes, and printed English. This profile uses counts measured with the
[Pleias-OCR printed recognizer](https://github.com/Pleias/pleias-ocr).
Scannequin runs offline with its usual Rust backend. It never renders text or loads a model.

```python
from glitchlings import Scannequin

scan = Scannequin(profile="pleias_print", seed=137)
print(scan("Invoice I7O5-8B, batch O17L-D0, order Q5L0."))
# Invoice 17O5-8B, batch O1TL-D0, order Q5L0.
```

A profile determines **which characters change**. A quality preset sets **how
degraded the scan is**. You can combine them with
`Scannequin(profile="pleias_print", preset="fax")`. The same profile is available
through `Auggie().ocr(profile="pleias_print")` and `ocr_artifacts`.

With burst and bias disabled, the printed profile samples each eligible
character independently, so even a short identifier can change. It multiplies
the base odds implied by `rate` by the ratio of each character's observed error
odds to the overall error odds for eligible characters.
At the calibration rate of `2073 / 127854` (about 1.62%), an uppercase
`O` changes about 19% of the time. Of its 232 observed substitutions, 212 were
`0`. Setting `rate=0` disables substitutions and `rate=1` changes every eligible
character with the other settings at their defaults.

Only single ASCII letter and digit substitutions are modeled. Use the default
profile for merges like `rn` → `m` and typographic normalization. Whitespace,
burst, and document bias settings remain available in all profiles.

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
Both measures describe error patterns on this synthetic sample. They do not
measure recognition accuracy or establish results for real scans, handwriting,
other scripts, or document layout.

To reproduce the measurements, use a development checkout with Glitchlings
installed. The reference run used Python 3.12, DejaVu 2.37 and Liberation 2.1.5
(regular Sans, Serif, and Mono faces). Install the following only in the
calibration environment.

```bash
python -m pip install 'pleias-ocr @ git+https://github.com/Pleias/pleias-ocr@4bff5df61aafdf34a3ed0fd70b3ef19c0ef7aa6f' \
    rapidfuzz==3.14.7 pillow==13.0.0 numpy==2.5.5 opencv-python-headless==5.1.0.95 onnxruntime==1.32.0
hf download PleIAs/Pleias-OCR onnx/rec_base.onnx onnx/vocabs.json \
    --revision 1b64b7684b082493708657aab7dd6fb39103ef70 --local-dir model
python benchmarks/calibrate_scannequin.py model/onnx counts.json --compare
cmp counts.json src/glitchlings/assets/ocr_pleias_print.json
```

The script writes counts separately. `--compare` evaluates the installed Rust
tables. Rebuild the extension after changing the bundled counts.

## Historical scans with Pleias-OCR

Use `profile="pleias_archive"` for historical English documents. This profile
includes both printed and handwritten material. It models isolated errors such
as `i` → `e` and `e` → `i`. It uses the same odds adjustment as `pleias_print`.
Only the counts ship with Glitchlings. Inference needs no PDFs, network or OCR model.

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
The references are human transcriptions cleaned with ChatGPT. They can contain
editorial changes or transcription errors.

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
in both outputs. These numbers describe which mistakes Scannequin can simulate
and how closely it matches their frequencies. They exclude missed text, layout
errors and merges. One evaluation page supplied no eligible positions.

Repeated names in small capitals contributed many case errors. As a sensitivity
check, excluding all six pages from the work `mss83434504` left 426 substitutions.
The archive table covered 257 (60.3%) and the print table covered 83 (19.5%).
The print profile remains a better fit for the synthetic codes above.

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

1. **Kolak & Resnik (2002)** - Noisy-channel OCR error modeling with parameter estimation

2. **Kanungo et al. (1994)** - "Nonlinear Global and Local Document Degradation Models"
   - [https://kanungo.com/pubs/ijist94-model.pdf](https://kanungo.com/pubs/ijist94-model.pdf)
   - Establishes blur/speckle/threshold as key degradation parameters

3. **Li, Lopresti, Nagy, Tompkins (1996)** - "Validation of Image Defect Models for Optical Character Recognition"
   - [https://sites.ecse.rpi.edu/~nagy/PDF_files/Li_Lopresti_Tompkins_PAMI96.pdf](https://sites.ecse.rpi.edu/~nagy/PDF_files/Li_Lopresti_Tompkins_PAMI96.pdf)
   - Framework for validating defect model generators

4. **Rice et al. / UNLV-ISRI Annual Tests (1995)** - Varied scanning at 200/300/400 dpi with different thresholds and fax resolutions

5. **Taghva et al.** - "Context beats Confusion"
   - [https://www.projectcomputing.com/resources/CorrectingNoisyOCR.pdf](https://www.projectcomputing.com/resources/CorrectingNoisyOCR.pdf)
   - Discusses weighted multi-character edits in OCR correction

6. **ICDAR Robust Reading Competitions**
   - [https://dl.acm.org/doi/abs/10.1007/s10032-004-0134-3](https://dl.acm.org/doi/abs/10.1007/s10032-004-0134-3)
   - Evaluates segmentation/localization as distinct failure modes

7. **Smith (2007)** - Tesseract architecture
   - Describes classic OCR pipeline (layout → connected-component analysis → segmentation → recognition)
