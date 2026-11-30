import time

import pytest

from presidio_fr import FrSiretRecognizer


@pytest.fixture(scope="module")
def recognizer():
    """Build the recognizer directly."""
    return FrSiretRecognizer()


@pytest.fixture(scope="module")
def entities():
    """Return the entity under test."""
    return ["FR_SIRET"]


@pytest.mark.parametrize(
    "text, expected",
    [
        # fmt: off
        # Head office of INSEE
        ("12002701600563", [(0, 14, 0.05)]),
        ("120 027 016 00563", [(0, 17, 0.3)]),
        # SIREN and NIC written as two groups
        ("120027016 00563", [(0, 15, 0.1)]),
        # A SIREN followed by a postal code is not a SIRET
        ("120027016 92120 Montrouge", []),
        ("120 027 016 92120 Montrouge", []),
        ("120027016\u00a000563", [(0, 15, 0.1)]),
        ("120027016\u202f00563", [(0, 15, 0.1)]),
        # No-break space and narrow no-break space
        ("120\u00a0027\u00a0016\u00a000563", [(0, 17, 0.3)]),
        ("120\u202f027\u202f016\u202f00563", [(0, 17, 0.3)]),
        # Embedded in text
        ("Établissement 120 027 016 00563, Montrouge.", [(14, 31, 0.3)]),
        # La Poste: head office passes Luhn, the Rennes establishment does not
        # but its digits sum to a multiple of 5
        ("35600000000048", [(0, 14, 0.05)]),
        ("35600000009075", [(0, 14, 0.05)]),
        ("356 000 000 09075", [(0, 17, 0.3)]),
        # La Poste: a number other than the head office passing Luhn only
        ("35600000012852", [(0, 14, 0.05)]),
        # La Poste: neither check passes
        ("35600000009076", []),
        # The multiple-of-5 rule applies to La Poste only
        ("12002701600006", []),
        # Lookalike: a 14-digit timestamp, fails the checksum
        ("20251231235959", []),
        # One digit off
        ("12002701600564", []),
        # Passes Luhn over 14 digits but the SIREN part does not
        ("12002700000005", []),
        # All zeros
        ("00000000000000", []),
        # Passes Luhn over 14 digits but the SIREN part is all zeros
        ("00000000000018", []),
        # Full-width digits: identifiers are written in ASCII digits
        (
            "\uff11\uff12\uff10\uff10\uff12\uff17\uff10\uff11\uff16\uff10\uff10\uff15\uff16\uff13",
            [],
        ),
        # Wrong length or separator
        ("1200270160056", []),
        ("120027016005630", []),
        ("120-027-016-00563", []),
        # Neighbouring digit groups do not hide the number
        ("9 120 027 016 00563", [(2, 19, 0.3)]),
        ("120 027 016 00563 2024", [(0, 17, 0.3)]),
        ("120 027 016 00563 356 000 000 09075", [(0, 17, 0.3), (18, 35, 0.3)]),
        # fmt: on
    ],
)
def test_when_siret_in_text_then_exact_spans_and_scores(
    text, expected, recognizer, entities
):
    """Spans and scores are exact; invalid or lookalike values are dropped."""
    results = recognizer.analyze(text, entities)

    assert [(r.start, r.end) for r in results] == [(s, e) for s, e, _ in expected]
    assert [r.score for r in results] == [pytest.approx(s) for *_, s in expected]
    assert all(r.entity_type == "FR_SIRET" for r in results)


def test_when_long_digit_groups_then_no_match(recognizer, entities):
    """A long adversarial input is handled without backtracking blow-up."""
    start = time.perf_counter()

    results = recognizer.analyze("123 " * 50_000, entities)

    assert results == []
    assert time.perf_counter() - start < 5


def test_when_context_is_empty_list_then_context_is_disabled():
    """An explicit empty context is kept, not replaced by the default."""
    assert FrSiretRecognizer(context=[]).context == []
    assert FrSiretRecognizer(context=None).context == FrSiretRecognizer.CONTEXT
