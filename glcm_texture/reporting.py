"""Scientific PNGs from frozen reports; never fit a model or predict Test."""

import io
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from .classification import METRICS, require, write_json_exclusive
from .features import texture_features
from .glcm import compute_glcm
from .preprocessing import quantize_grayscale, to_grayscale
from .visualization import plot_preprocessing
from examples.glcm_demo import synthetic_image
from scripts.create_leakage_free_splits import CLASSES, hash_file

MODEL_NAMES = {"svm_rbf": "SVM RBF", "random_forest": "Forêt aléatoire"}
METRIC_NAMES = ("Exactitude", "Précision\nmacro", "Rappel\nmacro", "F1 macro", "Exactitude\néquilibrée")
FIGURES = (
    "03_preparation_dataset/audit_doublons_reconstitue.png",
    "04_pretraitement_glcm/pretraitement_synthetique_regenere.png",
    "04_pretraitement_glcm/comparaison_symetrie_glcm.png",
    "05_caracteristiques/descripteurs_exemples_synthetiques.png",
    "06_classification/distribution_des_classes.png",
    "06_classification/comparaison_modeles_validation.png",
    "06_classification/matrice_confusion_validation_svm.png",
    "06_classification/matrice_confusion_validation_foret_aleatoire.png",
    "06_classification/matrice_confusion_test_final.png",
    "06_classification/tableau_des_metriques.png",
    "06_classification/rapport_par_classe_test_final.png",
)


def _export(fig, path: Path) -> dict:
    try:
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=300, facecolor="white",
                    metadata={"Software": "GLCM Texture Classification / Matplotlib"})
        content = buffer.getvalue()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(content)
        with Image.open(io.BytesIO(content)) as image:
            size, dpi = image.size, image.info["dpi"]
        return {"width": size[0], "height": size[1], "dpi": list(dpi), "sha256": hash_file(path)}
    finally:
        plt.close(fig)


def _distribution(audit):
    fig, ax = plt.subplots(figsize=(12, 5.8), layout="constrained")
    positions = np.arange(len(CLASSES))
    for offset, split, name, color, hatch in zip(
        (-.26, 0, .26), ("train", "validation", "test"),
        ("Entraînement", "Validation", "Test"), ("#0072B2", "#E69F00", "#009E73"), ("//", "..", "\\\\"),
    ):
        values = [audit["class_split_counts"][label][split] for label in CLASSES]
        bars = ax.bar(positions+offset, values, width=.24, label=name,
                      color=color, hatch=hatch, edgecolor="black", linewidth=.5)
        ax.bar_label(bars, fontsize=9, padding=3)
    ax.set_xticks(positions, CLASSES, rotation=20, ha="right")
    ax.set_ylim(0, max(max(c.values()) for c in audit["class_split_counts"].values())*1.22)
    ax.set_ylabel("Nombre d'images")
    counts = audit["split_counts"]
    ax.set_title(f"Répartition figée des huit classes DTD\nTrain {counts['train']} · Validation {counts['validation']} · Test {counts['test']}")
    ax.legend(ncols=3, loc="upper center")
    return fig


def _comparison(validation):
    fig, ax = plt.subplots(figsize=(11.5, 6), layout="constrained")
    x = np.arange(len(METRICS))
    for offset, family, color, hatch in ((-.18,"svm_rbf","#0072B2","//"),
                                         (.18,"random_forest","#D55E00","..")):
        record = validation["best_by_model"][family]
        values = [record["metrics"][metric] for metric in METRICS]
        bars = ax.bar(x+offset, values, .34, label=MODEL_NAMES[family], color=color,
                      hatch=hatch, edgecolor="black", linewidth=.5)
        ax.bar_label(bars, labels=[f"{v:.3f}" for v in values], fontsize=10, padding=4)
    ax.set_xticks(x, METRIC_NAMES)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Score (0 à 1)")
    count = validation["selected"]["samples"]
    ax.set_title(f"Comparaison sur Validation uniquement — {count} images\nMeilleure configuration de chaque famille ; critère primaire : F1 macro")
    ax.legend()
    return fig


def _confusion(record, title, color_limit):
    matrix = np.array(record["confusion_matrix"])
    fig, ax = plt.subplots(figsize=(10, 8), layout="constrained")
    image = ax.imshow(matrix, cmap="Blues", vmin=0, vmax=color_limit, interpolation="nearest")
    ax.set_xticks(range(8), record["classes"], rotation=35, ha="right")
    ax.set_yticks(range(8), record["classes"])
    ax.set_xlabel("Classe prédite")
    ax.set_ylabel("Classe réelle")
    ax.set_title(f"{title}\n{record['samples']} images · effectifs non normalisés")
    for row, column in np.ndindex(matrix.shape):
        value = matrix[row,column]
        ax.text(column,row,str(value),ha="center",va="center",
                color="white" if value > color_limit/2 else "black")
    fig.colorbar(image, ax=ax, label="Nombre d'images (échelle commune)")
    return fig


def _table(title, columns, rows, *, footnote="", size=(12, 6)):
    fig, ax = plt.subplots(figsize=size, layout="constrained")
    ax.axis("off")
    ax.set_title(title, pad=18)
    table = ax.table(cellText=rows, colLabels=columns, loc="center", cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2.6)
    for (row, _), cell in table.get_celld().items():
        cell.set_facecolor("#DCEAF4" if row == 0 else ("#F3F6F8" if row%2 else "white"))
        cell.set_edgecolor("#A0AAB3")
        if row == 0:
            cell.set_text_props(weight="bold")
    if footnote:
        fig.supxlabel(footnote, fontsize=10)
    return fig


def _metrics_table(validation, final):
    rows = []
    for family in ("svm_rbf", "random_forest"):
        record = validation["best_by_model"][family]
        rows.append([f"Validation\n{MODEL_NAMES[family]}",
                     *(f"{100*record['metrics'][key]:.2f} %" for key in METRICS)])
    rows.append([f"Test final unique\n{MODEL_NAMES[final['selected_family']]}",
                 *(f"{100*final['metrics'][key]:.2f} %" for key in METRICS)])
    return _table("Métriques mesurées — Validation et Test séparés",
                  ["Partition / modèle", *METRIC_NAMES], rows,
                  footnote=f"Validation : {validation['selected']['samples']} images · Test : {final['samples']} images · Aucune sélection sur Test", size=(12,5.5))


def _class_table(final):
    report = final["classification_report"]
    rows = [[label, *(f"{100*report[label][key]:.2f} %" for key in ("precision","recall","f1-score")),
             str(int(report[label]["support"]))] for label in CLASSES]
    return _table(f"Rapport par classe — Test final, {MODEL_NAMES[final['selected_family']]}",
                  ["Classe", "Précision", "Rappel", "F1", "Effectif"], rows,
                  footnote="Évaluation unique du modèle sélectionné sur Validation · zero_division=0", size=(11,7))


def _retro_audit(original):
    fig, axes = plt.subplots(1,2,figsize=(11,5.5),layout="constrained")
    paths = original["selected_image_count"]
    unique = original["selected_unique_image_sha256_count"]
    cross = original["cross_split_duplicate_group_count"]
    intra = len(original["duplicate_content_groups"]) - cross
    for ax, labels, values in ((axes[0], ["Chemins officiels", "Contenus uniques"], [paths,unique]),
                              (axes[1], ["Intra-partition", "Inter-partitions"], [intra,cross])):
        bars = ax.bar(labels,values,color=["#0072B2","#E69F00"],edgecolor="black")
        ax.bar_label(bars,padding=5)
        ax.set_ylim(0,max(values)*1.2)
        ax.set_ylabel("Effectif")
    axes[0].set_title("Sélection initiale et déduplication")
    axes[1].set_title("Paires dupliquées dans dotted")
    fig.suptitle("Phase 03 — audit reconstitué depuis le JSON conservé")
    fig.supxlabel("Illustration rétrospective ; aucune capture historique revendiquée",fontsize=10)
    return fig


def _retro_symmetry():
    q = quantize_grayscale(to_grayscale(synthetic_image()))
    directed = compute_glcm(q,symmetric=False,normed=False)[:2,:2,0,0]
    symmetric = compute_glcm(q,normed=False)[:2,:2,0,0]
    normalized = compute_glcm(q)[:2,:2,0,0]
    fig, axes = plt.subplots(1,3,figsize=(12,4.8),layout="constrained")
    for ax, values, title, maximum, unit in zip(
        axes, (directed,symmetric,normalized), ("Orientée C", "Symétrique C + Cᵀ", "Normalisée P"),
        (int(symmetric.max()),int(symmetric.max()),1), ("Effectif","Effectif","Probabilité"),
    ):
        image=ax.imshow(values,cmap="Blues",vmin=0,vmax=maximum,interpolation="nearest")
        ax.set_xticks([0,1])
        ax.set_yticks([0,1])
        ax.set(xlabel="Niveau voisin j",ylabel="Niveau de référence i",title=title)
        for row,column in np.ndindex(values.shape):
            value=values[row,column]
            text=str(int(value)) if unit == "Effectif" else f"{value:.3f}"
            ax.text(column,row,text,ha="center",va="center",color="white" if value>maximum/2 else "black")
        fig.colorbar(image,ax=ax,label=unit)
    fig.suptitle("Phase 04 — exemple synthétique recalculé : d=1, angle=0°")
    fig.supxlabel("Bloc des niveaux 0 et 1 ; les autres coefficients 16×16 sont nuls",fontsize=10)
    return fig


def _retro_features():
    p=np.zeros((16,16))
    p[:2,:2]=[[1/3,1/6],[1/6,1/3]]
    cases=(texture_features(np.full((2,2),.25)),texture_features(np.diag([.5,.5])),texture_features(p))
    labels=("ASM","Contraste","Corrélation","Variance des lignes","IDM","Entropie (bits)")
    rows=[[label,*(f"{case[index]:.4f}" for case in cases)] for index,label in enumerate(labels)]
    return _table("Phase 05 — descripteurs recalculés sur des exemples synthétiques",
                  ["Descripteur","Uniforme 2×2","Diagonale 2×2","Exemple image 4×4"],rows,
                  footnote="Régénération rétrospective · affichage arrondi à 4 décimales · aucune performance de classification",
                  size=(12,6))


def generate_figures(project_root: Path, output_root: Path) -> dict:
    """Regenerate from immutable measured JSONs; refuse any existing output."""
    paths=[output_root/path for path in FIGURES]
    manifest_path=output_root/"manifest_figures.json"
    if any(path.exists() for path in (*paths,manifest_path)):
        raise FileExistsError("Figure outputs already exist; use a fresh output directory")
    validation_path=project_root/"docs/results/06_classification/validation.json"
    final_path=project_root/"docs/results/06_classification/test_final.json"
    original_path=project_root/"data/metadata/dtd_split1_integrity.json"
    validation=json.loads(validation_path.read_text(encoding="utf-8"))
    final=json.loads(final_path.read_text(encoding="utf-8"))
    original=json.loads(original_path.read_text(encoding="utf-8"))
    require(final["validation_report_sha256"] == hash_file(validation_path), "Unrelated validation/Test reports")
    require(final["selected_candidate"] == validation["selected"]["candidate_id"], "Winner mismatch")
    limit=max(sum(row) for record in (*validation["best_by_model"].values(),final)
              for row in record["confusion_matrix"])
    builders=[
        lambda:_retro_audit(original),
        lambda:plot_preprocessing(synthetic_image()),
        _retro_symmetry, _retro_features,
        lambda:_distribution(validation["audit"]), lambda:_comparison(validation),
        lambda:_confusion(validation["best_by_model"]["svm_rbf"],"Validation — SVM RBF",limit),
        lambda:_confusion(validation["best_by_model"]["random_forest"],"Validation — Forêt aléatoire",limit),
        lambda:_confusion(final,f"Test final unique — {MODEL_NAMES[final['selected_family']]}",limit),
        lambda:_metrics_table(validation,final),lambda:_class_table(final),
    ]
    manifest={"dpi_requested":300,"figures":[],"source_sha256":{
        str(path.relative_to(project_root)).replace("\\","/"):hash_file(path)
        for path in (validation_path,final_path,original_path)},
        "note":"Phases 03–05 : régénérations rétrospectives, pas captures historiques. Phase 06 : résultats mesurés figés."}
    with plt.rc_context({"font.size":11,"axes.titlesize":13,"figure.titlesize":16,"font.family":"DejaVu Sans"}):
        for index,(relative,builder,path) in enumerate(zip(FIGURES,builders,paths)):
            fig=builder()
            if index == 1:
                fig.suptitle("Phase 04 — régénération rétrospective, image synthétique 4×4")
            info=_export(fig,path)
            manifest["figures"].append({"path":relative,"retrospective":index<4,**info})
    write_json_exclusive(manifest_path,manifest)
    return manifest
