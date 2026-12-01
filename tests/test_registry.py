import pytest
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.nlp_engine import SpacyNlpEngine
from presidio_analyzer.recognizer_registry import RecognizerRegistryProvider

import presidio_fr

NAMES = [
    "FrRnaRecognizer",
    "FrSirenRecognizer",
    "FrSiretRecognizer",
    "FrVatNumberRecognizer",
]


def test_add_recognizers_adds_the_four_for_each_language():
    registry = RecognizerRegistry(supported_languages=["fr", "en"])
    presidio_fr.add_recognizers(registry, languages=["fr", "en"])
    found = sorted(
        (type(r).__name__, r.supported_language) for r in registry.recognizers
    )
    assert found == sorted((n, lang) for n in NAMES for lang in ("fr", "en"))
    assert {r.country_code() for r in registry.recognizers} == {"fr"}


def test_a_single_language_may_be_given_as_a_string():
    registry = RecognizerRegistry(supported_languages=["fr"])
    presidio_fr.add_recognizers(registry, languages="fr")
    assert [r.supported_language for r in registry.recognizers] == ["fr"] * 4


def test_yaml_registry_finds_them_once_the_package_is_imported():
    registry = RecognizerRegistryProvider(
        registry_configuration={
            "supported_languages": ["fr"],
            "recognizers": [
                {
                    "name": name,
                    "type": "predefined",
                    "supported_languages": ["fr"],
                    "country_code": "fr",
                }
                for name in NAMES
            ],
        }
    ).create_recognizer_registry()
    assert sorted(type(r).__name__ for r in registry.recognizers) == NAMES


@pytest.fixture(scope="module")
def engine():
    pytest.importorskip("fr_core_news_sm")
    registry = RecognizerRegistry(supported_languages=["fr"])
    presidio_fr.add_recognizers(registry)
    nlp = SpacyNlpEngine(models=[{"lang_code": "fr", "model_name": "fr_core_news_sm"}])
    return AnalyzerEngine(registry=registry, nlp_engine=nlp, supported_languages=["fr"])


@pytest.mark.nlp
@pytest.mark.parametrize(
    "text, entity, score",
    [
        ("SIREN 120027016", "FR_SIREN", 0.4),
        ("Numéro SIRET : 12002701600563", "FR_SIRET", 0.4),
        ("Numéro de TVA : FR85120027016", "FR_VAT_NUMBER", 0.75),
        ("N° intracommunautaire FR85120027016", "FR_VAT_NUMBER", 0.75),
        ("RNA W2A1000000", "FR_RNA", 0.75),
        ("Le journal W2A1000000", "FR_RNA", 0.4),
        ("La gouvernance W2A1000000", "FR_RNA", 0.4),
        ("RCS Paris 552 049 447", "FR_SIREN", 0.4),
        ("Association W2A1000000", "FR_RNA", 0.75),
        ("Les associations W2A1000000", "FR_RNA", 0.75),
    ],
)
def test_french_context_raises_the_score(engine, text, entity, score):
    results = [r for r in engine.analyze(text, language="fr")]
    assert [(r.entity_type, pytest.approx(r.score)) for r in results] == [
        (entity, score)
    ]


@pytest.mark.nlp
def test_spaced_vat_number_also_reports_its_siren(engine):
    results = engine.analyze("FR 85 120 027 016", language="fr")
    assert {(r.entity_type, r.start, r.end) for r in results} == {
        ("FR_VAT_NUMBER", 0, 17),
        ("FR_SIREN", 6, 17),
    }
