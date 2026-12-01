"""Mesure la règle de clé SIREN / SIRET sur le stock Sirene ouvert (INSEE).

Lit UNE colonne d'identifiants dans le fichier parquet publié sur data.gouv.fr
(lecture distante par plages HTTP, rien d'autre n'est téléchargé), puis compte
combien d'identifiants passent la formule de Luhn, et regroupe les échecs.

Ne produit que des comptages agrégés. Les identifiants eux-mêmes ne sont ni
affichés (hors préfixe SIREN des familles d'échec) ni versionnés.

Usage :
    uv run --with duckdb --with numpy --with pyarrow python sirene.py etab CACHE
    uv run --with duckdb --with numpy --with pyarrow python sirene.py ul CACHE

CACHE : dossier existant où la colonne lue est gardée.
"""

import json
import sys
from collections import Counter
from pathlib import Path

import duckdb
import numpy as np
import pyarrow.parquet as pq

BASE = (
    "https://static.data.gouv.fr/resources/"
    "base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret/"
)
SOURCES = {
    "etab": (
        BASE + "20260901-090503/stock-stocketablissement-parquet.parquet",
        "siret",
        14,
    ),
    "ul": (BASE + "20260901-084858/stock-stockunitelegale-parquet.parquet", "siren", 9),
}
LA_POSTE_SIREN = 356000000


def digits(values: np.ndarray, width: int) -> np.ndarray:
    """Matrice (n, width) des chiffres, colonne 0 = chiffre de gauche."""
    out = np.empty((values.size, width), dtype=np.int8)
    rest = values.copy()
    for col in range(width - 1, -1, -1):
        out[:, col] = rest % 10
        rest //= 10
    return out


def luhn_sum(d: np.ndarray, double_from_right_even: bool) -> np.ndarray:
    """Somme de Luhn. Variante standard : on double les rangs pairs comptés
    depuis la droite (le dernier chiffre est de rang 1)."""
    width = d.shape[1]
    total = np.zeros(d.shape[0], dtype=np.int32)
    for col in range(width):
        rank_from_right = width - col
        doubled = (rank_from_right % 2 == 0) == double_from_right_even
        v = d[:, col].astype(np.int32)
        if doubled:
            v = v * 2
            v = np.where(v > 9, v - 9, v)
        total += v
    return total


def main(kind: str, cache_dir: Path) -> None:
    url, column, width = SOURCES[kind]
    cache = cache_dir / f"{column}.parquet"
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    footer_rows = con.execute(
        f"SELECT sum(num_rows) FROM parquet_file_metadata('{url}')"
    ).fetchone()[0]
    if not cache.exists():
        con.execute(
            f"COPY (SELECT {column} FROM read_parquet('{url}')) "
            f"TO '{cache}' (FORMAT parquet)"
        )
    raw = pq.read_table(cache).column(column).to_pylist()

    total = len(raw)
    nulls = sum(1 for v in raw if v is None)
    bad_shape = sum(
        1 for v in raw if v is not None and not (len(v) == width and v.isdigit())
    )
    values = np.array(
        [int(v) for v in raw if v is not None and len(v) == width and v.isdigit()],
        dtype=np.int64,
    )
    del raw
    distinct = int(np.unique(values).size)
    d = digits(values, width)

    standard = luhn_sum(d, double_from_right_even=True) % 10 == 0
    inverted = luhn_sum(d, double_from_right_even=False) % 10 == 0

    result = {
        "source": url,
        "colonne": column,
        "lignes_annoncees_par_le_fichier": int(footer_rows),
        "lignes_lues": total,
        "valeurs_nulles": nulls,
        "forme_invalide": bad_shape,
        "valeurs_testees": int(values.size),
        "valeurs_distinctes": distinct,
        "luhn_standard_passe": int(standard.sum()),
        "luhn_standard_echoue": int((~standard).sum()),
        "luhn_variante_inversee_passe": int(inverted.sum()),
    }

    failing = values[~standard]
    siren_of = failing // 10 ** (width - 9)
    families = Counter(siren_of.tolist())
    result["echecs_nombre_de_siren_distincts"] = len(families)
    result["echecs_par_siren_top10"] = [
        {"siren": f"{s:09d}", "echecs": n} for s, n in families.most_common(10)
    ]

    if width == 14:
        poste = values // 10**5 == LA_POSTE_SIREN
        poste_digits_sum = d[poste].sum(axis=1)
        poste_luhn = standard[poste]
        poste_mod5 = poste_digits_sum % 5 == 0
        result["la_poste"] = {
            "etablissements": int(poste.sum()),
            "passent_luhn": int(poste_luhn.sum()),
            "somme_des_chiffres_multiple_de_5": int(poste_mod5.sum()),
            "passent_luhn_ou_multiple_de_5": int((poste_luhn | poste_mod5).sum()),
            "ne_passent_ni_l_un_ni_l_autre": int((~(poste_luhn | poste_mod5)).sum()),
        }
        result["echecs_hors_la_poste"] = int((~standard & ~poste).sum())
        siren_part = digits(values // 10**5, 9)
        siren_ok = luhn_sum(siren_part, double_from_right_even=True) % 10 == 0
        result["siren_prefixe_passe_luhn"] = int(siren_ok.sum())
        result["siren_prefixe_echoue_luhn"] = int((~siren_ok).sum())

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
