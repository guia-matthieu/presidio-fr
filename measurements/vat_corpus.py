"""Test the VAT key formula on files holding French VAT numbers. No network call.

Usage: python vat_corpus.py FILE [FILE...]
"""

import re
import sys
from collections import Counter
from pathlib import Path

from presidio_fr._luhn import luhn_valid

PATTERN = re.compile(r"\bFR([0-9A-Z]{2})([0-9]{9})\b", re.IGNORECASE)

numbers = set()
for path in sys.argv[1:]:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    numbers |= {(key.upper(), siren) for key, siren in PATTERN.findall(text)}

counts = Counter()
for key, siren in numbers:
    if not key.isdigit():
        counts["key with letters"] += 1
    elif int(key) != (12 + 3 * (int(siren) % 97)) % 97:
        counts["numeric key departs from the formula"] += 1
    elif luhn_valid(siren):
        counts["key follows the formula, SIREN passes Luhn"] += 1
    else:
        counts["key follows the formula, SIREN fails Luhn"] += 1
print(len(numbers), "distinct numbers")
for label, count in counts.most_common():
    print(f"{count:8d}  {label}")
