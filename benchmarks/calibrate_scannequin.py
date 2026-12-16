"""Measure Pleias-OCR substitutions on low-resolution printed English and codes.

Run with the separate dependencies and local ONNX files described in
docs/glitchlings/scannequin.md. Only the aggregate counts go into the wheel.
"""

import argparse
import json
import random
import string
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pleias_ocr.rec import TextRecognizer
from pleias_ocr.route import tighten_strip_box
from pleias_ocr.runtime import OrtSession
from rapidfuzz.distance import Levenshtein

ASSETS = Path(__file__).resolve().parents[1] / "src/glitchlings/assets"
FONTS = (
    "DejaVuSerif",
    "DejaVuSans",
    "LiberationMono-Regular",
    "LiberationSerif-Regular",
    "LiberationSans-Regular",
    "DejaVuSansMono",
)


def sample_lines():
    """Keep every rendering of a given line on the same side of the split."""
    lexicon = json.loads((ASSETS / "lexemes/synonyms.json").read_text(encoding="utf-8"))
    words = sorted(
        {
            word
            for key, values in lexicon.items()
            if key != "_meta"
            for word in [key, *values]
            if word.isascii() and word.isalpha()
        }
    )
    rng = random.Random(42)
    rng.shuffle(words)
    for i in range(0, len(words) - 5, 6):
        code = "".join(rng.choices(string.ascii_uppercase + string.digits, k=8))
        yield " ".join(words[i : i + 6]).capitalize() + " " + code


def recognize(reader, text, font, size):
    """Run only the base printed recognizer on a blurred line with known bounds."""

    left, top, right, bottom = font.getbbox(text)
    image = Image.new("L", (right - left + 24, bottom - top + 24), 255)
    ImageDraw.Draw(image).text((12 - left, 12 - top), text, font=font, fill=0)
    dims = tuple(round(v * size / font.size) for v in image.size)
    image = image.resize(dims, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
    gray = np.asarray(image)
    box = tighten_strip_box(gray, [0, 0, *dims])
    result, _, _ = reader.read_page(
        gray, [box], {}, None, None, strip_mode=True, script="latin", handwriting=False
    )
    return result[0][0]


def substitutions(text, prediction):
    """Keep one-to-one Levenshtein replacement blocks between ASCII letters and digits."""
    for op, a, b, c, d in Levenshtein.opcodes(text, prediction):
        if op == "replace" and b - a == d - c == 1:
            pair = text[a], prediction[c]
            if all(char.isascii() and char.isalnum() for char in pair):
                yield pair


def compare_output(lines, observed, profiles, pairs=substitutions):
    """Compare the mix of observed errors with the installed Scannequin profiles."""
    from glitchlings.zoo.scannequin import ocr_artifacts

    corpus = "\n".join(lines)
    for profile in profiles:
        generated = Counter()
        for seed in range(200):
            result = ocr_artifacts(corpus, profile=profile, seed=seed, rate=0.02)
            generated.update(pairs(corpus, result))
        # Intersection of normalized histograms, equivalent to 1 - total variation.
        n_obs, n_gen = observed.total(), generated.total()
        if not n_gen:
            raise ValueError(f"No simulated substitutions for {profile}")
        overlap = sum(
            min(count / n_obs, generated[pair] / n_gen) for pair, count in observed.items()
        )
        print(f"{profile} substitution distribution overlap {overlap:.1%}")


def report(lines, observed, profiles, compare, pairs=substitutions):
    """Report directed pair coverage and optionally measure simulated frequencies."""
    if not observed:
        raise ValueError("No held-out substitutions")
    baseline = set()
    for line in (ASSETS / "ocr_confusions.tsv").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            source, *targets = line.split()
            baseline.update((source, t) for t in targets)
    tables = {"default": baseline}
    for label, data in profiles.items():
        tables[label] = {(s, t) for s, row in data.items() for t in row["errors"]}
    for label, table in tables.items():
        hits = sum(observed[pair] for pair in table)
        print(f"{label} covers {hits}/{observed.total()} held-out alphanumeric substitutions")
    if compare:
        compare_output(lines, observed, tables, pairs)


def measure(reader, compare):
    """Count substitutions supported by at least five lines and two typefaces."""
    lines = list(sample_lines())
    split = len(lines) * 4 // 5
    seen, counts, held_out = Counter(), Counter(), Counter()
    texts, fonts = defaultdict(set), defaultdict(set)
    for name in FONTS:
        font = ImageFont.truetype(name + ".ttf", 36)
        for size in (5, 6, 7):
            for i, text in enumerate(lines):
                pairs = substitutions(text, recognize(reader, text, font, size))
                if i >= split:
                    held_out.update(pairs)
                    continue
                seen.update(text)
                for pair in pairs:
                    counts[pair] += 1
                    texts[pair].add(i)
                    fonts[pair].add(name)

    profile = {}
    for pair, count in sorted(counts.items()):
        if len(texts[pair]) >= 5 and len(fonts[pair]) >= 2:
            source, target = pair
            row = profile.setdefault(source, {"seen": seen[source], "errors": {}})
            row["errors"][target] = count

    print(
        f"{split} calibration lines, {len(lines) - split} held out, {len(FONTS) * 3} renders each"
    )
    report(lines[split:], held_out, {"pleias_print": profile}, compare)
    return profile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "onnx", type=Path, help="Directory containing rec_base.onnx and vocabs.json"
    )
    parser.add_argument("output", type=Path, help="Destination for the measured JSON profile")
    parser.add_argument(
        "--compare", action="store_true", help="Also benchmark the installed glitchlings build"
    )
    args = parser.parse_args()
    reader = TextRecognizer(
        {"base": OrtSession(args.onnx / "rec_base.onnx", threads=2)},
        json.loads((args.onnx / "vocabs.json").read_text(encoding="utf-8")),
    )
    profile = measure(reader, args.compare)
    args.output.write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
