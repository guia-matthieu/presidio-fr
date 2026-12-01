# Measurements

The scripts read public files; only aggregate counts are kept here.

## SIREN and SIRET

Source: Sirene register, 1 September 2026, data.gouv.fr (INSEE, Licence Ouverte 2.0). Script: `sirene.py` (comments in French).

| Check | Result |
|---|---|
| SIREN passing Luhn | 30,020,346 of 30,020,346 |
| SIRET passing Luhn | 44,051,060 of 44,064,115 |
| SIRET whose first 9 digits are a valid SIREN | 44,064,115 of 44,064,115 |
| La Poste (SIREN 356000000), digit sum multiple of 5 | 13,089 of 13,130 |
| La Poste, Luhn or multiple of 5 | 13,130 of 13,130 |

One SIRET passes none of these rules. It is not handled.

## VAT numbers

147,680 distinct declared numbers: Wikidata property P3608 (2,107) and the public Peppol directory, scheme 9957 (145,597), both read on 4 October 2026; 24 are in both. The files are not republished: they can contain numbers of sole traders. Script: `vat_corpus.py`.

| Category | Wikidata | Peppol |
|---|---|---|
| Numeric key follows the formula, SIREN passes Luhn | 2,085 | 145,553 |
| Numeric key follows the formula, SIREN fails Luhn | 2 | 3 |
| Numeric key departs from the formula | 14 | 34 |
| Key with letters | 6 | 7 |

The numbers are declared, not certified. Every deviation was checked against VIES on 4 October 2026:

| Deviation | Valid in VIES |
|---|---|
| Numeric key departs from the formula | 0 of 48 |
| Key with letters | 5 of 13 |
| Follows the formula, SIREN fails Luhn | 2 of 5 (both start with 000, Monaco) |

`FrVatNumberRecognizer` 0.1.1 discards 53 of the 147,680 numbers: the 48 above and 5 of the 8 invalid keys with letters. It keeps the 5 valid keys with letters.

Formula: `(12 + 3 * (SIREN mod 97)) mod 97`.

## RNA

Source: `rna_waldec_20260901.zip`, French Ministry of the Interior, data.gouv.fr. Script: `rna_prefixes.py`.

2,306,094 numbers. 2,177,388 are W and 9 digits; 128,706 (5.6%) have a letter in third position: Corsica (2A, 2B) and overseas. The prefixes are in `rna_prefixes.json`; the pattern of `FrRnaRecognizer` matches all of them.

No check digit: 10.0% of the all-digit numbers pass Luhn, and 1.0% pass a mod 97 key, as chance would give.

## Not measured

The false positive rate on real French text.
