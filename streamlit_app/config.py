"""Configuration portable et conventions communes de l'interface."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 8 * 1024 * 1024
MAX_PIXELS = 4_000_000
BLUE = "#7355B7"
NAVY = "#302D35"
METRICS = {"accuracy": "Exactitude", "precision_macro": "Précision macro",
           "recall_macro": "Rappel macro", "f1_macro": "F1 macro",
           "balanced_accuracy": "Exactitude équilibrée"}
FEATURE_LABELS = {"asm": "Second moment angulaire", "contrast": "Contraste",
                  "correlation": "Corrélation", "variance": "Variance marginale",
                  "idm": "Moment inverse des différences", "entropy": "Entropie"}
REPORT_PATHS = {
    "validation8": "docs/results/06_classification/validation.json",
    "test8": "docs/results/06_classification/test_final.json",
    "selection7": "docs/results/07_feature_selection/train_cv.json",
    "validation7": "docs/results/07_feature_selection/validation.json",
    "selection4": "docs/results/08_four_class/class_selection.json",
    "comparison4": "docs/results/08_four_class/train_comparison.json",
    "validation4": "docs/results/08_four_class/validation.json",
}
MODELS = {
    "svm8": {"label": "SVM de référence · 8 classes", "path": "data/models/06_classification/selected_pipeline.pkl",
             "report": "validation8", "train_rows": 315},
    "svm4": {"label": "SVM complémentaire · 4 classes", "path": "data/models/08_four_class/selected_pipeline.pkl",
             "report": "validation4", "train_rows": 160},
}
