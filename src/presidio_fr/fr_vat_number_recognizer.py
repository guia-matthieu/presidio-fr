"""Recognizer for French VAT numbers."""

import re

from presidio_analyzer import Pattern, PatternRecognizer

from ._luhn import luhn_valid

_SEP = r"[ \u00a0\u202f]"
_MIXED_KEY = r"(?:[0-9][A-Z]|[A-Z][0-9])"
_SIREN = rf"(?:[0-9]{{9}}|[0-9]{{3}}{_SEP}[0-9]{{3}}{_SEP}[0-9]{{3}})"


class FrVatNumberRecognizer(PatternRecognizer):
    """Recognize French intra-community VAT numbers.

    Format: FR, a 2-character key, then a 9-digit SIREN. The key is two digits
    or contains letters. Separators (space, U+00A0, U+202F) may follow FR and
    the key, and split the SIREN in three groups.

    Numeric keys follow ``(12 + 3 * (SIREN mod 97)) mod 97``. No official French
    text publishing this formula was found; it is established by measurement
    (see measurements/README.md). A numeric key that departs from it is
    discarded. With a numeric key the SIREN part is not required to pass Luhn,
    as Monaco numbers do not.

    No rule was found for keys with letters. To tell them from words ("free",
    "FRET 120 027 016"), they must be in upper case, the SIREN part must pass
    Luhn, and a key of two letters is accepted in the compact form only.

    The checks only discard candidates; a pass leaves the pattern score
    unchanged.

    Source of the format: European Commission, VIES FAQ
    (``FRXX 999999999``, "X: A letter or a digit"):
    https://ec.europa.eu/taxation_customs/vies/

    :param patterns: List of patterns to be used by this recognizer
    :param context: List of context words to increase confidence in detection
    :param supported_language: Language this recognizer supports
    :param supported_entity: The entity this recognizer can detect
    :param name: Name of this recognizer
    """

    COUNTRY_CODE = "fr"

    PATTERNS = [
        Pattern("FR VAT (medium)", r"\bFR[0-9A-Z]{2}[0-9]{9}\b", 0.4),
        Pattern(
            "FR VAT spaced (medium)",
            rf"\bFR(?:{_SEP}[0-9]{{2}}{_SEP}?{_SIREN}|[0-9]{{2}}{_SEP}{_SIREN}"
            rf"|[0-9]{{5}}{_SEP}[0-9]{{3}}{_SEP}[0-9]{{3}})\b",
            0.3,
        ),
        Pattern(
            "FR VAT spaced, key with a letter (medium)",
            rf"\b(?-i:FR(?:{_SEP}{_MIXED_KEY}{_SEP}?|{_MIXED_KEY}{_SEP}){_SIREN})\b",
            0.3,
        ),
    ]

    # Not "vat" alone: context matches substrings ("private", "elevator")
    CONTEXT = ["tva", "intracommunautaire"]

    def __init__(
        self,
        patterns: list[Pattern] | None = None,
        context: list[str] | None = None,
        supported_language: str = "fr",
        supported_entity: str = "FR_VAT_NUMBER",
        name: str | None = None,
    ):
        patterns = patterns if patterns else self.PATTERNS
        context = self.CONTEXT if context is None else context
        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns,
            context=context,
            supported_language=supported_language,
            name=name,
        )

    def invalidate_result(self, pattern_text: str) -> bool:
        """
        Check if the pattern text cannot be validated as a FR_VAT_NUMBER entity.

        :param pattern_text: Text detected as pattern by regex
        :return: True if invalidated
        """
        compact = re.sub(_SEP, "", pattern_text)
        key, siren = compact[2:4], compact[4:]
        if siren == "000000000":
            return True
        if key.isdigit():
            return int(key) != (12 + 3 * (int(siren) % 97)) % 97
        return not compact.isupper() or not luhn_valid(siren)
