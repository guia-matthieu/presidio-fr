"""French business identifier recognizers for Presidio."""

from collections.abc import Iterable

from presidio_analyzer import RecognizerRegistry

from .fr_rna_recognizer import FrRnaRecognizer
from .fr_siren_recognizer import FrSirenRecognizer
from .fr_siret_recognizer import FrSiretRecognizer
from .fr_vat_number_recognizer import FrVatNumberRecognizer

__all__ = [
    "FrRnaRecognizer",
    "FrSirenRecognizer",
    "FrSiretRecognizer",
    "FrVatNumberRecognizer",
    "add_recognizers",
]


def add_recognizers(
    registry: RecognizerRegistry, languages: str | Iterable[str] = ("fr",)
) -> None:
    """Add the four recognizers to a registry, once per language."""
    if isinstance(languages, str):
        languages = (languages,)
    for language in languages:
        for recognizer in (
            FrSirenRecognizer,
            FrSiretRecognizer,
            FrVatNumberRecognizer,
            FrRnaRecognizer,
        ):
            registry.add_recognizer(recognizer(supported_language=language))
