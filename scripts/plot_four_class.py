"""Scientific figures from frozen reports, without fit or prediction calls."""

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

from glcm_texture.classification import require, write_json_exclusive
from glcm_texture.reporting import _export
from scripts.create_leakage_free_splits import hash_file

ROOT = Path(__file__).resolve().parents[1]


def confusion(record, title):
    matrix = np.asarray(record["confusion_matrix"])
    maximum = max(matrix.sum(axis=1))
    fig, ax = plt.subplots(figsize=(8, 6.5), layout="constrained")
    im = ax.imshow(matrix, vmin=0, vmax=maximum, cmap="Blues", interpolation="nearest")
    ax.set_xticks(range(4), record["classes"], rotation=25, ha="right")
    ax.set_yticks(range(4), record["classes"])
    ax.set(xlabel="Classe prédite", ylabel="Classe réelle", title=title)
    for i, j in np.ndindex(matrix.shape):
        ax.text(j, i, str(matrix[i, j]), ha="center", va="center",
                color="white" if matrix[i, j] > maximum/2 else "black")
    fig.colorbar(im, ax=ax, label="Nombre d'images")
    fig.supxlabel(f"{record['samples']} observations · effectifs, sans normalisation", fontsize=10)
    return fig


def generate_figures(reports, output, baseline_path=None):
    reports, output = Path(reports), Path(output)
    if output.exists():
        raise FileExistsError("Choose a fresh figure directory")
    baseline_path = ROOT / "docs/results/06_classification/validation.json" if baseline_path is None else Path(baseline_path)
    paths = [reports / n for n in ("class_selection.json", "train_comparison.json", "validation.json")]
    ranking, comparison, validation = [json.loads(p.read_text(encoding="utf-8")) for p in paths]
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))["selected"]
    require(comparison["class_selection_sha256"] == hash_file(paths[0]), "Class report mismatch")
    require(validation["train_comparison_sha256"] == hash_file(paths[1]), "Model report mismatch")
    require(comparison["classes"] == validation["classes"] == ranking["selected_classes"], "Class order mismatch")
    manifest = {"source_sha256": dict(zip(("class_selection", "train_comparison", "four_class_validation", "eight_class_historical_validation"),
                                           (hash_file(p) for p in [*paths, baseline_path]))),
                "dpi_requested": 300, "figures": [],
                "warning": "Train CV conditioned on selected classes; Validation reused; 4/8 tasks not directly comparable."}

    def save(fig, name):
        manifest["figures"].append({"path": name, **_export(fig, output / name)})

    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 11, "axes.titlesize": 13}):
        rows = ranking["ranking"][::-1]
        fig, ax = plt.subplots(figsize=(10, 7), layout="constrained")
        bars = ax.barh([r["class"] for r in rows], [r["f1_mean"] for r in rows],
                       xerr=[r["f1_std"] for r in rows], capsize=3,
                       color=["#0072B2" if r["class"] in comparison["classes"] else "#999999" for r in rows])
        for bar, r in zip(bars, rows):
            if r["class"] in comparison["classes"]:
                bar.set_hatch("//")
        ax.scatter([r["stability_score"] for r in rows], range(8), marker="D", color="black",
                   label="Score F1 moyen − 0,5 × écart-type", zorder=3)
        ax.set(xlim=(min(0, min(r["stability_score"] for r in rows)), 1), xlabel="F1 (0 à 1)",
               title="Classement sur les 315 Train — SVM à huit classes\nBarres : F1 moyen ± écart-type sur cinq plis")
        ax.legend(handles=[Patch(facecolor="#0072B2", hatch="//", label="Classe retenue"),
                           *ax.get_legend_handles_labels()[0]], loc="lower right", fontsize=9)
        save(fig, "classement_huit_classes_train.png")

        classes = comparison["classes"]
        fig, ax = plt.subplots(figsize=(9, 5.5), layout="constrained")
        positions = np.arange(4)
        for offset, counts, label, color, hatch in ((-.18, comparison["train_counts"], "Train", "#0072B2", "//"),
                                                  (.18, validation["validation_counts"], "Validation", "#E69F00", "..")):
            bars = ax.bar(positions+offset, [counts[c] for c in classes], .34, color=color, hatch=hatch, label=label)
            ax.bar_label(bars, padding=4)
        ax.set_xticks(positions, classes)
        ax.set(ylim=(0, 50), ylabel="Nombre d'images", title="Sous-ensemble complémentaire — labels et partitions préservés")
        ax.legend()
        fig.supxlabel(f"Train : {comparison['train_samples']} · Validation : {validation['samples']} · aucun sous-ensemble Test créé", fontsize=10)
        save(fig, "repartition_quatre_classes.png")

        fig, axes = plt.subplots(1, 3, figsize=(12, 5.5), layout="constrained")
        for ax, metric, title in zip(axes, ("accuracy", "f1_macro", "balanced_accuracy"),
                                     ("Exactitude", "F1 macro", "Exactitude équilibrée")):
            values = [comparison["summary"][f][metric]["mean"] for f in ("svm", "forest")]
            errors = [comparison["summary"][f][metric]["std"] for f in ("svm", "forest")]
            bars = ax.bar(["SVM RBF", "Forêt"], values, yerr=errors, capsize=4,
                          color=["#0072B2", "#D55E00"], edgecolor="black", hatch="//")
            ax.bar_label(bars, labels=[f"{v:.3f}" for v in values], padding=25, fontsize=10)
            ax.set(ylim=(0, 1), title=title)
        fig.suptitle("Comparaison conditionnelle sur Train — mêmes cinq plis")
        fig.supxlabel("Écart-type des plis, pas intervalle de confiance · classes déjà sélectionnées sur Train", fontsize=10)
        save(fig, "comparaison_modeles_train.png")

        model_name = {"svm": "SVM RBF", "forest": "Forêt aléatoire"}[validation["family"]]
        save(confusion(validation, "Validation — contrôle secondaire de développement\nModèle figé : "+model_name),
             "matrice_confusion_validation.png")
        save(confusion(comparison["models"][comparison["winner"]]["oof"],
                       "Train — prédictions hors pli du modèle retenu\nRésultat conditionnel aux quatre classes sélectionnées"),
             "matrice_confusion_train_oof.png")

        fig, axes = plt.subplots(1, 2, figsize=(11, 6), layout="constrained")
        for ax, metric, title in zip(axes, ("accuracy", "f1_macro"), ("Exactitude", "F1 macro")):
            values = [baseline["metrics"][metric], validation["metrics"][metric]]
            bars = ax.bar([f"8 classes\n{baseline['samples']} Validation", f"4 classes\n{validation['samples']} Validation"],
                          values, color=["#999999", "#0072B2"], hatch="//", edgecolor="black")
            ax.bar_label(bars, labels=[f"{v*100:.2f} %" for v in values], padding=5)
            ax.set(ylim=(0, 1), title=title)
        fig.suptitle("Comparaison de contexte — deux tâches différentes")
        fig.supxlabel("Validation déjà utilisée · classes et effectifs différents\nUne hausse ne démontre pas un progrès sur le problème original à huit classes", fontsize=10)
        save(fig, "comparaison_contextuelle_quatre_huit_classes.png")
    write_json_exclusive(output / "manifest_figures.json", manifest)
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=ROOT / "docs/results/08_four_class")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    generate_figures(args.reports, args.output)
