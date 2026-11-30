"""Count the two-character prefixes of RNA numbers in the official extract.

Source: French Ministry of the Interior, RNA_waldec, data.gouv.fr dataset
58e53811c751df03df38f42d. Reads the ``id`` column only.

Usage: python rna_prefixes.py rna_waldec_20260901.zip
"""

import collections
import csv
import io
import json
import re
import sys
import zipfile

csv.field_size_limit(10**9)
prefixes = collections.Counter()
rows = other = 0
with zipfile.ZipFile(sys.argv[1]) as archive:
    for name in sorted(n for n in archive.namelist() if n.endswith(".csv")):
        with archive.open(name) as raw:
            text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
            reader = csv.reader(text, delimiter=";")
            column = next(reader).index("id")
            for row in reader:
                if len(row) <= column:
                    continue
                rows += 1
                value = row[column].strip()
                if re.fullmatch(r"W[0-9][0-9A-Z][0-9]{7}", value):
                    prefixes[value[1:3]] += 1
                else:
                    other += 1
print(
    json.dumps(
        {
            "rows": rows,
            "other_shapes": other,
            "prefixes": dict(sorted(prefixes.items())),
        },
        indent=1,
    )
)
