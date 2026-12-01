import pytest

from presidio_fr import FrVatNumberRecognizer


@pytest.fixture(scope="module")
def recognizer():
    return FrVatNumberRecognizer()


@pytest.mark.parametrize(
    "text, expected",
    [
        # INSEE, La Poste, SNCF: valid in VIES
        ("FR85120027016", [(0, 13, 0.4)]),
        ("FR39356000000", [(0, 13, 0.4)]),
        ("FR35552049447", [(0, 13, 0.4)]),
        ("fr85120027016", [(0, 13, 0.4)]),
        # Spaced forms, one result each
        ("FR 85120027016", [(0, 14, 0.3)]),
        ("FR85 120027016", [(0, 14, 0.3)]),
        ("FR 85 120027016", [(0, 15, 0.3)]),
        ("FR 85 120 027 016", [(0, 17, 0.3)]),
        ("FR85 120 027 016", [(0, 16, 0.3)]),
        ("FR\u00a085\u202f120\u00a0027\u00a0016", [(0, 17, 0.3)]),
        ("TVA : FR85120027016.", [(6, 19, 0.4)]),
        # Numeric key that departs from the formula
        ("FR86120027016", []),
        ("FR 86 120 027 016", []),
        # Passes the formula and Luhn, invalid in VIES
        ("FR12000000000", []),
        # Right key, Luhn failure: kept, Monaco numbers have this form
        ("FR15000000001", [(0, 13, 0.4)]),
        # Numeric key, other groupings and cases
        ("FR85120 027 016", [(0, 15, 0.3)]),
        ("FR85120\u00a0027\u202f016", [(0, 15, 0.3)]),
        ("fr 85 120027016", [(0, 15, 0.3)]),
        ("FR86120 027 016", []),
        # Key with letters: upper case, SIREN passing Luhn
        ("FRXX120027016", [(0, 13, 0.4)]),
        ("FR0A120027016", [(0, 13, 0.4)]),
        ("FR 0A 120027016", [(0, 15, 0.3)]),
        ("FR0A 120 027 016", [(0, 16, 0.3)]),
        ("FRXX123456789", []),
        ("FR0A123456789", []),
        ("fr0a120027016", []),
        # Words are not keys
        ("free123456789", []),
        ("free120027016", []),
        ("from202611301", []),
        ("FREE 123456789", []),
        ("FROM 120027016", []),
        ("FRET 120 027 016", []),
        ("FR XX 120027016", []),
        ("FR LE 120027016", []),
        ("FR AU 120027016", []),
        ("FR le 120027016", []),
        # Known limit: a compact upper-case word with a SIREN passing Luhn
        ("FRET120027016", [(0, 13, 0.4)]),
        # IBAN and lookalikes
        ("FR7630006000011234567890189", []),
        ("FR76 3000 6000 0112 3456 7890 189", []),
        ("FR76 300 060 000 112", []),
        ("fr-FR 12 345678901", []),
        # Wrong length, other country, no prefix
        ("FR8512002701", []),
        ("FR851200270160", []),
        ("DE85120027016", []),
        ("85120027016", []),
    ],
)
def test_exact_spans_and_scores(text, expected, recognizer):
    results = recognizer.analyze(text, ["FR_VAT_NUMBER"])
    assert [(r.start, r.end) for r in results] == [(s, e) for s, e, _ in expected]
    assert [r.score for r in results] == [pytest.approx(s) for *_, s in expected]
    assert all(r.entity_type == "FR_VAT_NUMBER" for r in results)


def test_empty_context_is_kept():
    assert FrVatNumberRecognizer(context=[]).context == []
