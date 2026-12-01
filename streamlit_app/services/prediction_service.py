"""Inférence seule : pipelines locaux historiques authentifiés, jamais de fit."""

import pickle
from pathlib import Path
import warnings

import numpy as np
import sklearn
from sklearn.exceptions import InconsistentVersionWarning
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
import streamlit as st

from glcm_texture.features import FEATURE_COLUMNS
from scripts.create_leakage_free_splits import CLASSES
from streamlit_app.config import MODELS, ROOT
from streamlit_app.services.data_service import digest, file_stamp, report


def model_status(model_id, root=ROOT):
    if model_id not in MODELS:
        return {"available": False, "reason": "Modèle non pris en charge : aucune simulation de classifieur n'est autorisée."}
    spec = MODELS[model_id]
    path = Path(root) / spec["path"]
    if not path.is_file():
        return {"available": False, "reason": "Artefact local absent. Aucun modèle n'est entraîné automatiquement ; les résultats historiques restent consultables."}
    try:
        expected = report(spec["report"], root)["model_sha256"]
        if digest(path) != expected:
            raise ValueError("Empreinte du modèle différente du rapport historique.")
        version = report("validation8" if model_id == "svm8" else "selection4", root)["sklearn_version"]
        if version != sklearn.__version__:
            raise ValueError("Version scikit-learn incompatible avec l'artefact historique.")
        return {"available": True, "expected_sha256": expected, "stamp": file_stamp(path)}
    except (OSError, KeyError, ValueError) as error:
        return {"available": False, "reason": str(error)}


@st.cache_resource(max_entries=4, show_spinner=False)
def _load(model_id, root, expected_sha256, stamp):
    spec = MODELS[model_id]
    path = Path(root) / spec["path"]
    if digest(path) != expected_sha256:
        raise ValueError("Le modèle a changé depuis la vérification.")
    # Chemin fixe du dépôt et empreinte validée ; jamais un pickle importé.
    with warnings.catch_warnings():
        warnings.simplefilter("error", InconsistentVersionWarning)
        with path.open("rb") as stream:
            model = pickle.load(stream)
    if not isinstance(model, Pipeline) or list(model.named_steps) != ["scaler", "classifier"]:
        raise ValueError("Le pipeline historique attendu est absent.")
    scaler, classifier = model.named_steps["scaler"], model.named_steps["classifier"]
    if not isinstance(scaler, StandardScaler) or not isinstance(classifier, SVC):
        raise ValueError("Le scaler ou le classifieur ne correspond pas au SVM historique.")
    if model.n_features_in_ != 72 or scaler.n_features_in_ != 72 or scaler.n_samples_seen_ != spec["train_rows"]:
        raise ValueError("Dimensions ou apprentissage du scaler incompatibles.")
    if classifier.kernel != "rbf" or classifier.C != 100 or classifier.gamma != .01:
        raise ValueError("Paramètres du SVM incompatibles.")
    baseline = report("validation8", root)
    if tuple(baseline["audit"]["feature_columns"]) != FEATURE_COLUMNS:
        raise ValueError("Ordre historique des caractéristiques incompatible.")
    expected_classes = set(CLASSES) if model_id == "svm8" else {"knitted", "cracked", "striped", "fibrous"}
    if set(map(str, model.classes_)) != expected_classes:
        raise ValueError("Classes de l'artefact incompatibles avec le protocole.")
    if model_id == "svm4":
        comparison = report("comparison4", root)
        if (report("validation4", root)["train_comparison_sha256"] != digest(Path(root)/"docs/results/08_four_class/train_comparison.json")
                or comparison["class_selection_sha256"] != digest(Path(root)/"docs/results/08_four_class/class_selection.json")
                or report("selection4", root)["audit"]["feature_csv_sha256"] != baseline["audit"]["feature_csv_sha256"]):
            raise ValueError("Provenance du modèle à quatre classes incohérente.")
    return model


def predict(vector, model_id, columns=FEATURE_COLUMNS, root=ROOT):
    if tuple(columns) != FEATURE_COLUMNS:
        raise ValueError("L'ordre des 72 caractéristiques doit rester strictement historique.")
    values = np.asarray(vector, dtype=np.float64)
    if values.shape != (72,) or not np.isfinite(values).all():
        raise ValueError("La prédiction exige un vecteur de 72 valeurs numériques finies.")
    status = model_status(model_id, root)
    if not status["available"]:
        raise ValueError(status["reason"])
    model = _load(model_id, str(root), status["expected_sha256"], status["stamp"])
    x = values.reshape(1, -1)
    label = str(model.predict(x)[0])
    scores = np.asarray(model.decision_function(x))[0]
    if scores.shape != (len(model.classes_),) or not np.isfinite(scores).all():
        raise ValueError("Scores de décision indisponibles ou incompatibles.")
    return {"label": label, "classes": list(map(str, model.classes_)), "scores": scores,
            "model": MODELS[model_id]["label"], "model_sha256": status["expected_sha256"]}
