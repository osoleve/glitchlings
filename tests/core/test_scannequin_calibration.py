"""Exercise PDF calibration safeguards without downloading data or running an OCR model."""

from collections import Counter
from difflib import SequenceMatcher

import pytest

from benchmarks.calibrate_scannequin_pdf import aligned_positions, fit, select_pages


def test_pdf_sampling_is_stable_and_filters_per_collection():
    def page(name, **changes):
        return {
            "pdf_relpath": f"train:{name}",
            "natural_text": "long enough " * 10,
            "primary_language": "en",
            "is_table": False,
            "is_diagram": False,
            **changes,
        }

    rows = [page(f"first/{i}.pdf") for i in range(100)]
    rows.extend(
        [
            page("second/one.pdf"),
            page("second/two.pdf", is_table=True),
            page("second/three.pdf", primary_language="fr"),
            page("second/four.pdf", natural_text=None),
            page("second/five.pdf", pdf_relpath="eval:other.pdf"),
        ]
    )
    selected = select_pages(rows, "train")
    assert selected == select_pages(reversed(rows), "train")
    assert len(selected) == 97
    assert {key for key in selected if not key.startswith("first/")} == {"second/one.pdf"}


@pytest.mark.parametrize(
    ("reference", "prediction", "expected", "errors"),
    [
        ("abcde", "abcde", "  c  ", {}),
        ("abcde", "abede", "  c  ", {("c", "e"): 1}),
        ("abcde", "abéde", "     ", {}),
        ("abcde", "abde", "     ", {}),
        ("abcde", "abXYe", "     ", {}),
        ("abcde", "abcXe", "     ", {}),
        ("abcde", "abXYcde", "     ", {}),
    ],
)
def test_count_only_glyphs_with_two_exact_neighbors_on_each_side(
    reference, prediction, expected, errors
):
    edits = SequenceMatcher(None, reference, prediction).get_opcodes()
    assert aligned_positions(reference, prediction, edits) == (expected, errors)


def test_fit_requires_distinct_pages_and_collections():
    page = ("first/0", "ccc", Counter({("c", "e"): 2}))
    with pytest.raises(ValueError, match="Insufficient"):
        fit([page] * 6)
    pages = [(f"first/{i}", *page[1:]) for i in range(5)]
    with pytest.raises(ValueError, match="Insufficient"):
        fit(pages)
    pages.append(("second/1", "cc", Counter({("c", "e"): 1, ("c", "o"): 1})))
    assert fit(pages) == {"c": {"seen": 17, "errors": {"e": 11}}}
