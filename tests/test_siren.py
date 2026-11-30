import time

import pytest

from presidio_fr import FrSirenRecognizer


@pytest.fixture(scope="module")
def recognizer():
    """Build the recognizer directly."""
    return FrSirenRecognizer()


@pytest.fixture(scope="module")
def entities():
    """Return the entity under test."""
    return ["FR_SIREN"]


@pytest.mark.parametrize(
    "text, expected",
    [
        # fmt: off
        # INSEE's own SIREN, and the example of the INSEE schema documentation
        ("120027016", [(0, 9, 0.05)]),
        ("422260208", [(0, 9, 0.05)]),
        ("120 027 016", [(0, 11, 0.1)]),
        # No-break space and narrow no-break space
        ("120\u00a0027\u00a0016", [(0, 11, 0.1)]),
        ("120\u202f027\u202f016", [(0, 11, 0.1)]),
        # Embedded in text
        ("Immatriculée sous le numéro 120 027 016.", [(28, 39, 0.1)]),
        ("FR 85 120027016", [(6, 15, 0.05)]),
        ("120027016 et 422260208", [(0, 9, 0.05), (13, 22, 0.05)]),
        # Lookalike: counter-example given by INSEE, fails the checksum
        ("123456789", []),
        ("Commande 123 456 789", []),
        # One digit off
        ("120027017", []),
        # Passes Luhn but is not an assigned number
        ("000000000", []),
        # Wrong length or separator
        ("12002701", []),
        ("1200270160", []),
        ("120-027-016", []),
        ("120.027.016", []),
        # A shorter neighbouring digit group does not hide the number
        ("1 120 027 016", [(2, 13, 0.1)]),
        ("120 027 016 2", [(0, 11, 0.1)]),
        ("120 027 016 422 260 208", [(0, 11, 0.1), (12, 23, 0.1)]),
        ("SIREN 120 027 016 15 rue de la Paix", [(6, 17, 0.1)]),
        ("SIREN 120 027 016 92120 Montrouge", [(6, 17, 0.1)]),
        # Known limit: a 3-digit group before the number is tried first,
        # fails the checksum, and the scan resumes past the real start
        ("422 120 027 016", []),
        # The first 9 digits of a spaced SIRET are a SIREN
        ("120 027 016 00563", [(0, 11, 0.1)]),
        ("120 027 016 12346", [(0, 11, 0.1)]),
        ("120027016 00563", [(0, 9, 0.05)]),
        ("120027016 92120 Montrouge", [(0, 9, 0.05)]),
        # A compact SIRET holds no separate SIREN
        ("12002701600563", []),
        # Full-width digits: identifiers are written in ASCII digits
        ("\uff11\uff12\uff10\uff10\uff12\uff17\uff10\uff11\uff16", []),
        # fmt: on
    ],
)
def test_when_siren_in_text_then_exact_spans_and_scores(
    text, expected, recognizer, entities
):
    """Spans and scores are exact; invalid or lookalike values are dropped."""
    results = recognizer.analyze(text, entities)

    assert [(r.start, r.end) for r in results] == [(s, e) for s, e, _ in expected]
    assert [r.score for r in results] == [pytest.approx(s) for *_, s in expected]
    assert all(r.entity_type == "FR_SIREN" for r in results)


def test_when_long_digit_groups_then_no_match(recognizer, entities):
    """A long adversarial input is handled without backtracking blow-up."""
    start = time.perf_counter()

    results = recognizer.analyze("123 " * 50_000, entities)

    assert results == []
    assert time.perf_counter() - start < 5


def test_when_context_is_empty_list_then_context_is_disabled():
    """An explicit empty context is kept, not replaced by the default."""
    assert FrSirenRecognizer(context=[]).context == []
    assert FrSirenRecognizer(context=None).context == FrSirenRecognizer.CONTEXT
