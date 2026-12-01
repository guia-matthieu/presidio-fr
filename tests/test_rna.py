import pytest

from presidio_fr import FrRnaRecognizer


@pytest.fixture(scope="module")
def recognizer():
    return FrRnaRecognizer()


@pytest.mark.parametrize(
    "text, expected",
    [
        # Synthetic values on measured prefixes
        ("W751000000", [(0, 10, 0.4)]),
        ("w751000000", [(0, 10, 0.4)]),
        ("W2A1000000", [(0, 10, 0.4)]),
        ("W2B2000000", [(0, 10, 0.4)]),
        ("W9G1000000", [(0, 10, 0.4)]),
        ("W9R2000000", [(0, 10, 0.4)]),
        ("W9F1000000", [(0, 10, 0.4)]),
        # Alsace-Moselle: 159 numbers in the register
        ("W671000000", [(0, 10, 0.4)]),
        ("Association W2A1000000, Ajaccio", [(12, 22, 0.4)]),
        # The label right before the number; "rna" inside a word is not a label
        ("RNA W2A1000000", [(4, 14, 0.75)]),
        ("RNA : W2A1000000", [(6, 16, 0.75)]),
        ("RNA n° W2A1000000", [(7, 17, 0.75)]),
        ("n° RNA\u00a0: W2A1000000", [(9, 19, 0.75)]),
        ("numéro RNA (W2A1000000)", [(12, 22, 0.75)]),
        ("journal W2A1000000", [(8, 18, 0.4)]),
        # Prefixes absent from the register
        ("W001000000", []),
        ("W2C1000000", []),
        ("W3A1000000", []),
        ("W9Z1000000", []),
        ("W201000000", []),
        ("W961000000", []),
        # Wrong length or shape
        ("W75100000", []),
        ("W7510000000", []),
        ("X751000000", []),
        ("AW751000000", []),
        ("W75 1000000", []),
    ],
)
def test_exact_spans_and_scores(text, expected, recognizer):
    results = recognizer.analyze(text, ["FR_RNA"])
    assert [(r.start, r.end) for r in results] == [(s, e) for s, e, _ in expected]
    assert [r.score for r in results] == [pytest.approx(s) for *_, s in expected]


def test_empty_context_is_kept():
    assert FrRnaRecognizer(context=[]).context == []
