# presidio-fr

French business identifiers for [Presidio](https://github.com/data-privacy-stack/presidio). Independent package, not maintained by the Presidio team.

| Entity | Identifier | Check |
|---|---|---|
| `FR_SIREN` | Legal unit, 9 digits | Luhn |
| `FR_SIRET` | Establishment, 14 digits | Luhn on the SIRET and on its SIREN; La Poste rule |
| `FR_VAT_NUMBER` | Intra-community VAT number | Numeric key |
| `FR_RNA` | Association (RNA), Corsica and overseas included | Territory prefix |

Every rule comes from an official text or from a measurement: see [measurements](measurements/README.md).

## Install

```
pip install git+https://github.com/guia-matthieu/presidio-fr
python -m spacy download fr_core_news_sm
```

## Use

```python
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.nlp_engine import SpacyNlpEngine

from presidio_fr import add_recognizers

registry = RecognizerRegistry(supported_languages=["fr"])
add_recognizers(registry)
nlp = SpacyNlpEngine(models=[{"lang_code": "fr", "model_name": "fr_core_news_sm"}])
analyzer = AnalyzerEngine(
    registry=registry, nlp_engine=nlp, supported_languages=["fr"]
)
for result in analyzer.analyze("SIRET 120 027 016 00563", language="fr"):
    print(result)
```

Once the package is imported, the recognizers can also be named in a Presidio YAML registry (`type: predefined`, `country_code: fr`).

## Limits

- A check only discards candidates. A random number passes Luhn one time in ten, so scores stay low without a context word such as "SIREN" nearby.
- The first 9 digits of a spaced SIRET, and the SIREN of a spaced VAT number, are also reported as `FR_SIREN`.
- A VAT key with letters is not checked: no rule was found.
- The false positive rate on real French text is not measured.
- Business identifiers only. No NIR, no health identifiers.

A pull request proposes `FR_SIREN` and `FR_SIRET` to Presidio itself ([#2321](https://github.com/data-privacy-stack/presidio/pull/2321)). If it is merged, use the Presidio versions: they have the same names.

## Test

```
uv sync
uv pip install https://github.com/explosion/spacy-models/releases/download/fr_core_news_sm-3.8.0/fr_core_news_sm-3.8.0-py3-none-any.whl
uv run --no-sync pytest
```

## En français

Détecteurs des identifiants d'entreprises et d'associations françaises pour Presidio : SIREN, SIRET, numéro de TVA, RNA (Corse et outre-mer compris). Chaque règle est sourcée ou mesurée. Retours bienvenus dans les issues, en français ou en anglais.

## License

MIT
