"""Rebuild five scientific figures from frozen Phase-07 CV reports only."""

import io
import json
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from glcm_texture.classification import write_json_exclusive
from glcm_texture.features import FEATURE_COLUMNS
from scripts.create_leakage_free_splits import hash_file
from scripts.experiment_feature_selection import write_csv_exclusive

FILENAMES = ("comparaison_quatre_experiences.png", "correlations_train.png",
             "classement_information_mutuelle.png", "frequences_selection.png",
             "dimension_et_f1_macro.png")
COLORS = ("#0072B2", "#009E73", "#D55E00", "#CC79A7")


def generate_figures(reports, output):
    reports, output = Path(reports), Path(output)
    if output.exists():
        raise FileExistsError("Figure directory already exists; choose a fresh path")
    report_path = reports / "train_cv.json"
    result = json.loads(report_path.read_text(encoding="utf-8"))
    names = np.asarray(FEATURE_COLUMNS)
    d_records = [r for r in result["fold_results"] if r["experiment"] == "D"]
    mi = np.asarray([[r["selection"]["mutual_information"][n] for n in names] for r in d_records])
    means, deviations = mi.mean(axis=0), mi.std(axis=0, ddof=1)
    order = sorted(range(72), key=lambda i: (-means[i], names[i]))
    rows = [{"feature": n, "mi_mean_nats": float(means[i]), "mi_std_nats": float(deviations[i]),
             **{f"selected_folds_{e}": result["summary"][e]["selection_frequency"][n] for e in "ABCD"}}
            for i, n in enumerate(names)]
    # Metadata/aggregate scores, never the local image feature CSV.
    ranking_path = reports / "feature_analysis.csv"
    analysis = io.StringIO(newline="")
    writer = csv.DictWriter(analysis, fieldnames=tuple(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    if ranking_path.exists() and ranking_path.read_text(encoding="utf-8") != analysis.getvalue():
        raise ValueError("Existing feature analysis differs from frozen CV report")
    manifest = {"source_sha256": hash_file(report_path), "dpi_requested": 300, "figures": [],
                "uncertainty": "Sample SD across 15 overlapping outer folds; not confidence intervals."}
    output.mkdir(parents=True)

    def save(fig, filename):
        try:
            buffer = io.BytesIO()
            fig.savefig(buffer, format="png", dpi=300, facecolor="white")
            path = output / filename
            with path.open("xb") as stream:
                stream.write(buffer.getvalue())
            with Image.open(path) as image:
                width, height = image.size
                dpi = list(image.info["dpi"])
            manifest["figures"].append({"path": filename, "sha256": hash_file(path),
                                        "width": width, "height": height, "dpi": dpi})
        finally:
            plt.close(fig)

    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 11, "axes.titlesize": 14}):
        fig, axes = plt.subplots(1, 3, figsize=(13, 5.5), layout="constrained")
        for ax, metric, title in zip(axes, ("f1_macro", "accuracy", "balanced_accuracy"),
                                     ("F1 macro", "Exactitude", "Exactitude équilibrée")):
            values = [result["summary"][e][metric]["mean"] for e in "ABCD"]
            errors = [result["summary"][e][metric]["std"] for e in "ABCD"]
            bars = ax.bar(list("ABCD"), values, yerr=errors, capsize=4, color=COLORS,
                          hatch="//", edgecolor="black", linewidth=.5)
            ax.bar_label(bars, labels=[f"{v:.3f}" for v in values], padding=24, fontsize=10)
            ax.set(ylim=(0, 1), title=title, ylabel="Score (0 à 1)")
        fig.suptitle("Train uniquement — mêmes 15 plis externes pour A, B, C, D")
        fig.supxlabel("A : 72 originales · B : doublons exacts retirés · C : corrélations · D : MI, CV imbriquée\nBarres d'erreur : écart-type des plis, pas intervalle de confiance", fontsize=10)
        save(fig, FILENAMES[0])

        fig, ax = plt.subplots(figsize=(15, 14), layout="constrained")
        image = ax.imshow(result["train_correlation"], vmin=-1, vmax=1, cmap="RdBu_r", interpolation="nearest")
        ax.set_xticks(range(72), names, rotation=90, fontsize=6)
        ax.set_yticks(range(72), names, fontsize=6)
        ax.set_title("Corrélations de Pearson — 315 observations Train\nIllustration descriptive ; C est réajusté dans chaque pli")
        fig.colorbar(image, ax=ax, label="r de Pearson (−1 à 1)", shrink=.75)
        save(fig, FILENAMES[1])

        top = np.asarray(order[:20][::-1])
        fig, ax = plt.subplots(figsize=(11, 8), layout="constrained")
        ax.barh(names[top], means[top], xerr=deviations[top], capsize=3, color=COLORS[0])
        ax.set(xlabel="Information mutuelle estimée (nats)", xlim=(0, None),
               title="20 scores MI moyens les plus élevés\nScores des apprentissages externes D ; écart-type sur 15 plis")
        fig.supxlabel("Association univariée avec les classes ; ce n'est pas l'importance du SVM", fontsize=10)
        save(fig, FILENAMES[2])

        fig, ax = plt.subplots(figsize=(16, 6.5), layout="constrained")
        x = np.arange(72)
        for offset, e, color in ((-.2, "C", COLORS[2]), (.2, "D", COLORS[3])):
            ax.bar(x+offset, [result["summary"][e]["selection_frequency"][n] for n in names],
                   .38, color=color, label=e, edgecolor="black", linewidth=.3,
                   hatch="//" if e == "C" else "..")
        ax.set_xticks(x, names, rotation=90, fontsize=6)
        ax.set(ylim=(0, 16), ylabel="Nombre de plis externes (sur 15)",
               title="Stabilité de sélection — toutes les 72 caractéristiques")
        ax.legend(title="Stratégie")
        save(fig, FILENAMES[3])

        fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
        for e, color in zip("ABCD", COLORS):
            records = [r for r in result["fold_results"] if r["experiment"] == e]
            counts = [r["selection"]["n_features"] for r in records]
            f1 = [r["metrics"]["f1_macro"] for r in records]
            ax.scatter(counts, f1, color=color, marker={"A":"o", "B":"s", "C":"^", "D":"D"}[e],
                       alpha=.65, label=e)
        ax.set(xlim=(0, 76), ylim=(0, 1), xlabel="Nombre de caractéristiques retenues",
               ylabel="F1 macro du pli externe", title="Dimension et F1 macro — résultats réels pli par pli")
        ax.legend(title="Stratégie")
        fig.supxlabel("Chaque point décrit un pli ; les plis répétés ne sont pas indépendants", fontsize=10)
        save(fig, FILENAMES[4])
    if not ranking_path.exists():
        write_csv_exclusive(ranking_path, tuple(rows[0]), rows)
    write_json_exclusive(output / "manifest_figures.json", manifest)
    print(f"Generated {len(manifest['figures'])} figures at 300 dpi; no training or prediction")
    return manifest


if __name__ == "__main__":
    import argparse
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=root / "docs/results/07_feature_selection")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    generate_figures(args.reports, args.output)
