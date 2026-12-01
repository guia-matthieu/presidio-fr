# Changelog

## 0.1.1

First published version. Changes since the unpublished 0.1.0:

- VAT: words are no longer taken for keys (`free123456789`, `FRET 120 027 016`). Keys with letters need upper case and a SIREN passing Luhn.
- VAT: `FR85120 027 016` and `fr 85 120027016` are found.
- VAT: "vat number" and "vat id" removed from the context; Presidio compares single words, so they had no effect.
- RNA: "journal" or "gouvernance" no longer raise the score.
- SIREN: a number next to "RCS" scores 0.4.
- `add_recognizers(registry, languages="fr")` accepts a string.
- README: the example also detects names, emails, phone numbers and IBANs; scores and limits are written down.
- `measurements/sirene.py`: the cache argument is documented.
