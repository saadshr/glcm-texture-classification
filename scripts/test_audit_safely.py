"""Exécuter les tests autorisés avec un garde sur les images Test réelles.

Les tests unitaires existants utilisent des estimateurs et métriques sur leurs
propres fixtures synthétiques. Aucun protocole historique n'est réexécuté.
"""

import csv
import json
import os
from pathlib import Path
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    os.chdir(root)
    sys.path.insert(0, str(root))
    forbidden = set()
    for name, column in (("dtd_split1_official_audit.csv", "split"),
                         ("dtd_split1_clean_manifest.csv", "experimental_split")):
        with (root / "data/metadata" / name).open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                if row[column] == "test":
                    forbidden.add(os.path.normcase(os.path.realpath(root / row["relative_image_path"])))
    attempts = []

    def guard(event, args):
        if event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
            if os.path.normcase(os.path.realpath(os.fsdecode(args[0]))) in forbidden:
                attempts.append(os.fsdecode(args[0]))
                raise RuntimeError("Ouverture d'une image Test réelle interdite pendant l'audit")

    sys.addaudithook(guard)
    import pytest

    code = pytest.main(["-q", "--deselect",
        "tests/test_feature_extraction.py::test_two_real_images_per_partition_are_finite_reproducible_and_unchanged[test]"])
    print(json.dumps({"chemins_test_proteges": len(forbidden), "tentatives_ouverture_test": len(attempts)}, ensure_ascii=False))
    sys.exit(code if not attempts else 1)


if __name__ == "__main__":
    main()
