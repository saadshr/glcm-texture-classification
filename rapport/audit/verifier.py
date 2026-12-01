"""Recouper le rapport et les archives, sans image DTD ni entraînement."""
from __future__ import annotations

import ast
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUT = Path(__file__).resolve().parent
KEYS = ("accuracy", "precision_macro", "recall_macro", "f1_macro", "balanced_accuracy")


def read_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def pct(value):
    return f"{100 * value:.2f}".replace(".", ",")


def main():
    tex = "\n".join((ROOT / "rapport/chapitres" / name).read_text(encoding="utf-8")
                    for name in ("01_cadre_donnees.tex", "04_realisation_resultats.tex"))
    rows = []

    def check_row(label, name, values, source):
        tables = re.findall(r"\\begin\{table\}.*?\\end\{table\}", tex, re.S)
        table = next(t for t in tables if f"\\label{{{label}}}" in t)
        expected = name + "&" + "&".join(values)
        compact = lambda s: re.sub(r"\s+", "", s).replace("$", "")
        if compact(expected) + r"\\" not in compact(table):
            raise ValueError(f"Ligne non conforme : {label}, {name}, {values}")
        rows.append({"tableau": label, "ligne": name, "source": source,
                     "valeurs_archivees_formatees": " ; ".join(values), "conforme": True})

    p6 = "docs/results/06_classification/validation.json"
    p6t = "docs/results/06_classification/test_final.json"
    p7 = "docs/results/07_feature_selection/train_cv.json"
    p7v = "docs/results/07_feature_selection/validation.json"
    p8s = "docs/results/08_four_class/class_selection.json"
    p8t = "docs/results/08_four_class/train_comparison.json"
    p8v = "docs/results/08_four_class/validation.json"
    v6, t6, s7, v7, s8, t8, v8 = map(read_json, (p6, p6t, p7, p7v, p8s, p8t, p8v))
    values6 = v6["best_by_model"]["svm_rbf"]["metrics"]
    for family, name in (("svm_rbf", "SVM RBF"), ("random_forest", "Random Forest")):
        check_row("tab:val06", name, [pct(v6["best_by_model"][family]["metrics"][k]) for k in KEYS], p6)
    names = ("Accuracy", "Précision macro", "Rappel macro", "F1 macro", "Balanced Accuracy")
    for label, source, report in (("tab:test06", p6t, t6), ("tab:val08", p8v, v8)):
        for name, key in zip(names, KEYS):
            check_row(label, name, [pct(report["metrics"][key])], source)
    for name, metrics, source in (("Référence 72", values6, p6), ("B, 60 variables", v7["metrics"], p7v)):
        check_row("tab:val07", name, [pct(metrics[k]) for k in KEYS], source)
    for experiment, name in (("A", "A : référence"), ("B", "B : doublons"),
                              ("C", "C : corrélation"), ("D", "D : MI imbriquée")):
        summary = s7["summary"][experiment]
        counts = summary["feature_counts"]
        size = str(min(counts)) if len(set(counts)) == 1 else f"{min(counts)}--{max(counts)}"
        values = [size] + [pct(summary[k]["mean"]) + r"\pm" + pct(summary[k]["std"])
                           for k in ("accuracy", "f1_macro", "balanced_accuracy")]
        check_row("tab:selection", name, values, p7)
    for item in s8["ranking"][:5]:
        name = item["class"] + (" (non retenue)" if item["class"] == "banded" else "")
        check_row("tab:classes4", name, [pct(item[k]) for k in ("f1_mean", "f1_std", "stability_score")], p8s)
    for family, name in (("svm", "SVM RBF"), ("forest", "Random Forest")):
        summary = t8["summary"][family]
        check_row("tab:cv08", name, [pct(summary[k]["mean"]) + r"\pm" + pct(summary[k]["std"])
                                    for k in ("accuracy", "f1_macro")], p8t)
    for name, metrics, source, role in (
        ("SVM, 8 classes, 72 variables", values6, p6, "Validation (315)"),
        ("B, 8 classes, 60 variables", v7["metrics"], p7v, "Validation (315)"),
        ("SVM, 8 classes, référence", t6["metrics"], p6t, "Test (314)"),
        ("SVM, 4 classes, complément", v8["metrics"], p8v, "Validation (160)")):
        check_row("tab:bilan", name, [role, pct(metrics["accuracy"]), pct(metrics["f1_macro"])], source)

    # Comparer les valeurs publiées : aucun recalcul à partir des prédictions.
    comparisons = read_csv("docs/results/07_feature_selection/comparison.csv")
    for item in comparisons:
        for metric in ("accuracy", "f1_macro", "balanced_accuracy"):
            for stat in ("mean", "std"):
                assert float(item[f"{metric}_{stat}"]) == s7["summary"][item["experiment"]][metric][stat]
    ranking = read_csv("docs/results/08_four_class/class_ranking.csv")
    assert len(ranking) == 8
    for item, archived in zip(ranking, s8["ranking"]):
        assert item["class"] == archived["class"]
        assert all(float(item[k]) == archived[k] for k in item if k != "class")
    analysis = {r["feature"]: r for r in read_csv("docs/results/07_feature_selection/feature_analysis.csv")}
    for feature in ("correlation_d1_a90", "idm_d3_a90", "idm_d3_a135", "contrast_d1_a0"):
        assert f"{float(analysis[feature]['mi_mean_nats']):.4f}".replace(".", ",") in tex
    assert s8["selected_classes"] == ["knitted", "cracked", "striped", "fibrous"]
    assert t8["train_samples"] == v8["fit_samples"] == v8["samples"] == 160
    assert v8["test_numeric_rows_loaded"] == v8["test_predictions"] == 0
    assert v8["metrics"]["accuracy"] == .625 and t6["samples"] == 314

    official = read_csv("data/metadata/dtd_split1_official_audit.csv")
    clean = read_csv("data/metadata/dtd_split1_clean_manifest.csv")
    assert len(official) == 960 and len(clean) == 944
    assert len({r["class_label"] for r in clean}) == 8
    assert len({r["sha256"] for r in clean}) == 944
    counts = dict(Counter(r["experimental_split"] for r in clean))
    assert counts == {"train": 315, "validation": 315, "test": 314}
    per_class = Counter((r["class_label"], r["experimental_split"]) for r in clean)
    for label in sorted({r["class_label"] for r in clean}):
        values = [per_class[label, split] for split in ("train", "validation", "test")]
        check_row("tab:dataset", label, list(map(str, values + [sum(values)])),
                  "data/metadata/dtd_split1_clean_manifest.csv")
    check_row("tab:dataset", "Total", ["315", "315", "314", "944"],
              "data/metadata/dtd_split1_clean_manifest.csv")
    integrity = read_json("data/metadata/dtd_split1_clean_integrity.json")
    assert integrity["duplicate_group_count"] == 16
    assert integrity["cross_official_split_duplicate_group_count"] == 8
    assert integrity["retained_reassignment_count"] == 0
    assert hashlib.sha256((ROOT / "data/metadata/dtd_split1_clean_manifest.csv").read_bytes()).hexdigest() == integrity["manifest_sha256"]

    # Exécuter seulement les exemples synthétiques ; jamais le chargement DTD ni fit.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from glcm_texture.features import texture_features, FEATURE_COLUMNS
    plt.show = lambda: None
    annex = (ROOT / "rapport/chapitres/annexes.tex").read_text(encoding="utf-8")
    blocks = re.findall(r"\\begin\{lstlisting\}[^\n]*\n(.*?)\\end\{lstlisting\}", annex, re.S)
    scope = {}
    for index, code in enumerate(blocks):
        tree = ast.parse(code)
        assert not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                       and n.func.attr in ("fit", "predict") for n in ast.walk(tree))
        if index:
            exec(compile(tree, "exemple_documentaire_synthetique", "exec"), scope)
    assert len(FEATURE_COLUMNS) == 72
    assert list(scope["pipeline"].named_steps) == ["scaler", "classifier"]
    np.testing.assert_allclose(texture_features(np.diag([.5, .5])), [.5, 0, 1, .25, 1, 1])
    np.testing.assert_allclose(texture_features(np.array([[1., 0], [0, 0]])), [1, 0, 0, 0, 1, 0])
    for angle in (1, 3):
        np.testing.assert_array_equal(scope["stack"][:, :, 0, angle], scope["stack"][:, :, 1, angle])
    plt.close("all")

    with (OUT / "metriques_verifiees.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    result = {"statut": "conforme", "lignes_de_tableaux_verifiees": len(rows),
              "csv_json_historiques_coherents": True, "exemples_synthetiques_valides": 4,
              "exemple_chargement_verifie_par_lecture_et_ast": True,
              "effectifs": counts, "images_uniques_sha256_manifestes": 944,
              "ouverture_images_dtd": False, "entrainement": False,
              "predictions_reexecutees": False, "metriques_recalculees": False}
    (OUT / "controles_scientifiques.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=True))


if __name__ == "__main__":
    main()
