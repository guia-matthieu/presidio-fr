"""Recognizer for French association register (RNA) numbers."""

from presidio_analyzer import Pattern, PatternRecognizer

_RNA = r"W(?:0[1-9]|1[0-9]|2[1-9AB]|[3-8][0-9]|9[0-5]|9[CFGJMNPRST])[0-9]{7}\b"
# A pattern, not a context word: context matches substrings ("journal")
_LABEL = r"(?<=\bRNA(?:\W{1,3}(?:n°|no|numéro))?\W{1,3})"


class FrRnaRecognizer(PatternRecognizer):
    """Recognize RNA numbers, the identifiers of French associations.

    Format: W, a 2-character territory prefix, then 7 digits. The prefix is a
    department number, 2A or 2B in Corsica, or 9 and a letter overseas. "W and
    9 digits", found on secondary sites, misses 5.6% of the register, all of
    Corsica included.

    The prefixes are those of the 2,306,094 numbers of the register of
    1 September 2026 (see measurements/README.md). There is no check digit.

    Source: French Ministry of the Interior, Répertoire national des
    associations:
    https://www.data.gouv.fr/datasets/58e53811c751df03df38f42d

    :param patterns: List of patterns to be used by this recognizer
    :param context: List of context words to increase confidence in detection
    :param supported_language: Language this recognizer supports
    :param supported_entity: The entity this recognizer can detect
    :param name: Name of this recognizer
    """

    COUNTRY_CODE = "fr"

    PATTERNS = [
        Pattern("RNA (medium)", rf"\b{_RNA}", 0.4),
        Pattern("RNA labelled (strong)", rf"\b{_LABEL}{_RNA}", 0.75),
    ]

    CONTEXT = ["association"]

    def __init__(
        self,
        patterns: list[Pattern] | None = None,
        context: list[str] | None = None,
        supported_language: str = "fr",
        supported_entity: str = "FR_RNA",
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
