# presidio-fr

French business identifiers for [Presidio](https://github.com/data-privacy-stack/presidio). Independent package, not maintained by the Presidio team.

| Entity | Identifier | Check |
|---|---|---|
| `FR_SIREN` | Legal unit, 9 digits | Luhn |
| `FR_SIRET` | Establishment, 14 digits | Luhn on the SIRET and on its SIREN; La Poste rule |
| `FR_VAT_NUMBER` | Intra-community VAT number | Numeric key; Luhn if the key has letters |
| `FR_RNA` | Association (RNA), Corsica and overseas included | Territory prefix |

Every rule comes from an official text or from a measurement: see [measurements](https://github.com/guia-matthieu/presidio-fr/blob/main/measurements/README.md).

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

nlp = SpacyNlpEngine(models=[{"lang_code": "fr", "model_name": "fr_core_news_sm"}])
nlp.load()
registry = RecognizerRegistry(supported_languages=["fr"])
# Presidio's own recognizers: names, emails, phone numbers, IBANs...
registry.load_predefined_recognizers(languages=["fr"], nlp_engine=nlp)
add_recognizers(registry)
analyzer = AnalyzerEngine(registry=registry, nlp_engine=nlp, supported_languages=["fr"])
text = "Marie Dupont, marie.dupont@example.org, SIRET 120 027 016 00563"
for result in analyzer.analyze(text, language="fr"):
    print(result)
```

`add_recognizers` only adds the four identifiers above. Without `load_predefined_recognizers`, names, emails, phone numbers and IBANs are not detected.

Once the package is imported, the recognizers can also be named in a Presidio YAML registry (`type: predefined`, `country_code: fr`).

## Scores

| Entity | Pattern alone | With a label |
|---|---|---|
| `FR_SIREN` | 0.05 compact, 0.1 spaced | 0.4 to 0.45 with "SIREN"; 0.4 next to "RCS" |
| `FR_SIRET` | 0.05 compact, 0.1 or 0.3 spaced | 0.4 to 0.65 with "SIRET" |
| `FR_VAT_NUMBER` | 0.4 compact, 0.3 spaced | 0.75 or 0.65 with "TVA" |
| `FR_RNA` | 0.4 | 0.75 with "RNA" or "association" |

`score_threshold=0.4` keeps labelled numbers and drops a bare SIREN or SIRET and an unlabelled spaced VAT number; 0.5 also drops most labelled SIREN and compact SIRET, and unlabelled VAT and RNA numbers. With no threshold, about one 9-digit number in ten is reported as a SIREN. These scores are not calibrated on real text.

## Limits

- A check only discards candidates. A random number passes Luhn one time in ten.
- A 3-digit group before a spaced SIREN can hide it: `422 120 027 016` is not found.
- Another number after "RCS" can be taken for the SIREN when it passes Luhn: `RCS Paris au capital de 120 027 016 euros`.
- A SIREN followed by a postal code can pass as a SIRET: `120027016 75003`.
- Not found: dots or hyphens as separators (`552.049.447`), `W 751234567`. A SIRET cut by a line break is reported as a SIREN only.
- The first 9 digits of a spaced SIRET, and the SIREN of a VAT number written with a separator before it, are also reported as `FR_SIREN`.
- A VAT key with letters has no known rule. It is accepted in upper case with a SIREN passing Luhn, and a key of two letters in the compact form only. An upper-case word glued to such a SIREN is still reported: `FRET120027016`.
- The false positive rate on real French text is not measured.
- Street addresses are not handled, and the small spaCy model makes mistakes on names. Read the output before relying on it.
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
