"""Measure isolated Pleias-OCR substitutions on scanned Library of Congress pages.

See docs/glitchlings/scannequin.md for pinned inputs. Read one shard per split
from allenai/olmOCR-mix-1025 locally. Only aggregate counts go into Glitchlings.
"""

import argparse
import hashlib
import json
import subprocess
import tarfile
from collections import Counter, defaultdict
from pathlib import Path


def select_pages(rows, archive):
    """Sample up to 96 English prose pages per collection, independently of row order."""
    groups = defaultdict(list)
    for row in rows:
        shard, name = row["pdf_relpath"].split(":", 1)
        text = row["natural_text"] or ""
        if shard != archive or row["primary_language"] != "en":
            continue
        if row["is_table"] or row["is_diagram"] or len(text) < 100 or "<table" in text:
            continue
        groups[name.split("/")[0]].append((name, text))

    def key(item):
        return hashlib.sha256(item[0].encode()).digest()

    return {name: text for rows in groups.values() for name, text in sorted(rows, key=key)[:96]}


def pages(root, split):
    """Stream the selected PDFs without extracting archive paths onto disk."""
    import pyarrow.parquet as pq

    stem = f"02_loc_transcripts_{split}"
    archive = f"pdf_tarballs/{stem}_00000.tar.gz"
    rows = pq.read_table(root / f"{stem}.parquet").to_pylist()
    selected = select_pages(rows, archive)
    if not selected:
        raise ValueError(f"No usable {split} pages")
    with tarfile.open(root / archive, "r|gz") as bundle:
        for member in bundle:
            if member.name in selected and member.isfile():
                yield member.name, selected.pop(member.name), bundle.extractfile(member).read()
    if selected:
        raise ValueError(f"Missing {len(selected)} PDFs from {archive}")


def recognize(reader, pdf):
    """Read the rendered image only, ignoring any embedded PDF text layer."""
    import cv2
    import numpy as np

    image = subprocess.check_output(
        ["pdftoppm", "-singlefile", "-scale-to", "2048", "-gray", "-"], input=pdf
    )
    gray = cv2.imdecode(np.frombuffer(image, np.uint8), cv2.IMREAD_GRAYSCALE)
    result = reader.predict_image(gray, script="latin", handwriting="auto", single_line=False)
    return " ".join(element.get("text", "") for element in result["json"]["elements"])


def aligned_positions(text, prediction, edits):
    """Require two exact neighbors on each side of both correct and misread glyphs.

    Mask excluded positions with spaces to preserve the local boundaries when
    simulating errors. A missed paragraph must not become a run of substitutions.
    """
    masked = [" "] * len(text)
    errors = Counter()
    for i, (op, a, b, c, d) in enumerate(edits):
        if op == "equal":
            for j in range(a + 2, b - 2):
                if text[j].isascii() and text[j].isalnum():
                    masked[j] = text[j]
        elif op == "replace" and b - a == d - c == 1 and 0 < i < len(edits) - 1:
            before, after = edits[i - 1], edits[i + 1]
            if before[0] != "equal" or after[0] != "equal":
                continue
            if before[2] - before[1] < 2 or after[2] - after[1] < 2:
                continue
            pair = text[a], prediction[c]
            if all(char.isascii() and char.isalnum() for char in pair):
                masked[a] = text[a]
                errors[pair] += 1
    return "".join(masked), errors


def align(text, prediction):
    """Apply the same isolation criterion to OCR output and simulated mistakes."""
    from rapidfuzz.distance import Levenshtein

    edits = Levenshtein.opcodes(text, prediction).as_list()
    return aligned_positions(text, prediction, edits)


def simulated_errors(corpus, result):
    """Align pages independently, keeping spaces that mask excluded positions."""
    errors = Counter()
    for text, prediction in zip(corpus.split("\n"), result.split("\n"), strict=True):
        errors.update(align(text, prediction)[1])
    return errors


def observations(samples):
    """Align each page separately, collapsing whitespace and preserving case."""
    for name, text, prediction in samples:
        masked, errors = align(" ".join(text.split()), " ".join(prediction.split()))
        yield name, masked, errors


def fit(observed):
    """Keep pairs supported by five distinct pages across at least two collections."""
    seen, counts = Counter(), Counter()
    support, collections = defaultdict(set), defaultdict(set)
    for name, masked, errors in observed:
        seen.update(masked)
        counts.update(errors)
        for pair in errors:
            support[pair].add(name)
            collections[pair].add(name.split("/")[0])

    profile = {}
    for pair, count in sorted(counts.items()):
        source, target = pair
        if len(support[pair]) >= 5 and len(collections[pair]) >= 2:
            row = profile.setdefault(source, {"seen": seen[source], "errors": {}})
            row["errors"][target] = count
    if not profile:
        raise ValueError("Insufficient calibration data")
    return profile


def measure(train, evaluation, compare):
    """Fit on the training collections only, then evaluate on a different collection."""
    if __package__:
        from .calibrate_scannequin import ASSETS, report
    else:
        from calibrate_scannequin import ASSETS, report

    training = list(observations(train))
    training_groups = {name.split("/")[0] for name, _, _ in training}
    profile = fit(training)
    held_out = Counter()
    lines = []
    for name, masked, errors in observations(evaluation):
        if name.split("/")[0] in training_groups:
            raise ValueError("Evaluation collection also appears in training")
        held_out.update(errors)
        lines.append(masked)

    printed = json.loads((ASSETS / "ocr_pleias_print.json").read_text(encoding="utf-8"))
    count = sum(len(row["errors"]) for row in profile.values())
    errors = sum(sum(row["errors"].values()) for row in profile.values())
    seen = sum(row["seen"] for row in profile.values())
    print(f"{len(training)} training pages, {len(lines)} held out")
    print(f"{count} directed pairs, calibration rate {errors}/{seen}")
    profiles = {"pleias_print": printed, "pleias_archive": profile}
    report(lines, held_out, profiles, compare, pairs=simulated_errors)
    return profile


def main():
    import cv2
    from pleias_ocr import PleiasOCR

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("onnx", type=Path, help="Complete Pleias-OCR ONNX directory")
    parser.add_argument("dataset", type=Path, help="Local olmOCR-mix-1025 directory")
    parser.add_argument("output", type=Path, help="Destination for the measured counts")
    parser.add_argument("--compare", action="store_true", help="Benchmark installed profiles")
    args = parser.parse_args()
    cv2.setNumThreads(1)
    reader = PleiasOCR.from_pretrained(args.onnx, threads=1)

    def samples(split):
        for name, text, pdf in pages(args.dataset, split):
            yield name, text, recognize(reader, pdf)

    profile = measure(samples("train"), samples("eval"), args.compare)
    args.output.write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
