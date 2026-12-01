"""Exploratory four-class GLCM experiment, with Train-only class selection."""

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, classification_report,
    confusion_matrix, precision_recall_fscore_support,
)
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from .classification import Partition, require
from scripts.create_leakage_free_splits import CLASSES


def check_partition(partition, role, classes):
    require(partition.name == role, f"Expected {role} role")
    require(partition.X.shape == (len(partition.y), 72) and np.isfinite(partition.X).all(),
            "Expected finite 72-column features")
    require(set(partition.y) == set(classes), "Unexpected classes")
    require(len(partition.hashes) == len(partition.image_paths) == len(partition.y), "Invalid provenance")
    require(len(set(partition.hashes)) == len(partition.y), "Repeated image hash")


def pipeline_for(family):
    if family == "svm":
        return Pipeline([("scaler", StandardScaler()),
                         ("classifier", SVC(kernel="rbf", C=100, gamma=.01, random_state=42))])
    if family == "forest":
        return Pipeline([("classifier", RandomForestClassifier(
            n_estimators=200, max_depth=None, min_samples_leaf=1,
            max_features="sqrt", random_state=42, n_jobs=1))])
    raise ValueError("Unknown model family")


def evaluate(y_true, y_pred, classes):
    require(len(y_true) == len(y_pred) > 0, "Invalid prediction length")
    require(set(y_true) == set(classes) and set(y_pred).issubset(classes), "Unexpected prediction classes")
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=list(classes), average="macro", zero_division=0)
    return {"samples": len(y_true), "classes": list(classes),
            "metrics": {"accuracy": float(accuracy_score(y_true, y_pred)),
                        "precision_macro": float(precision), "recall_macro": float(recall),
                        "f1_macro": float(f1), "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred))},
            "confusion_matrix": confusion_matrix(y_true, y_pred, labels=list(classes)).tolist(),
            "classification_report": classification_report(y_true, y_pred, labels=list(classes),
                                                            output_dict=True, zero_division=0)}


def oof_predictions(train, family, classes):
    """One prediction per Train observation; scaler refitted in each fold."""
    check_partition(train, "train", classes)
    require(min(np.count_nonzero(train.y == c) for c in classes) >= 5, "Five folds need five rows per class")
    predictions = np.empty(len(train.y), dtype=train.y.dtype)
    visits = np.zeros(len(train.y), dtype=int)
    fold_ids = np.full(len(train.y), -1, dtype=int)
    folds = []
    for fold, (fit, reserved) in enumerate(StratifiedKFold(5, shuffle=True, random_state=42).split(train.X, train.y)):
        require(not set(fit) & set(reserved), "Overlapping CV rows")
        model = pipeline_for(family).fit(train.X[fit], train.y[fit])
        predicted = model.predict(train.X[reserved])
        predictions[reserved] = predicted
        visits[reserved] += 1
        fold_ids[reserved] = fold
        result = evaluate(train.y[reserved], predicted, classes)
        precision, recall, f1, support = precision_recall_fscore_support(
            train.y[reserved], predicted, labels=list(classes), zero_division=0)
        folds.append({"fold": fold, "fit_indices": fit.tolist(), "reserved_indices": reserved.tolist(),
                      "metrics": result["metrics"], "per_class": {
                          c: {"precision": float(precision[i]), "recall": float(recall[i]),
                              "f1": float(f1[i]), "support": int(support[i])} for i, c in enumerate(classes)},
                      "scaler_samples_seen": int(model.named_steps["scaler"].n_samples_seen_) if family == "svm" else None})
    require(np.all(visits == 1), "OOF coverage must be exactly once")
    return {"folds": folds, "oof": evaluate(train.y, predictions, classes),
            "predictions": predictions.tolist(), "fold_ids": fold_ids.tolist()}


def rank_classes(train):
    check_partition(train, "train", CLASSES)
    report = oof_predictions(train, "svm", CLASSES)
    ranking = []
    for c in CLASSES:
        row = {"class": c}
        for metric in ("precision", "recall", "f1"):
            scores = [fold["per_class"][c][metric] for fold in report["folds"]]
            row[metric+"_mean"] = float(np.mean(scores))
            row[metric+"_std"] = float(np.std(scores, ddof=1))
        i = list(CLASSES).index(c)
        row["correct_oof"] = int(report["oof"]["confusion_matrix"][i][i])
        row["support"] = int(np.count_nonzero(train.y == c))
        row["stability_score"] = row["f1_mean"]-.5*row["f1_std"]
        ranking.append(row)
    ranking.sort(key=lambda r: (-r["stability_score"], -r["f1_mean"], r["f1_std"], r["class"]))
    selected = [r["class"] for r in ranking[:4]]
    return {**report, "ranking": ranking, "selected_classes": selected,
            "rule": "descending mean_f1 - 0.5*sample_sd_f1; then mean_f1 descending, sd ascending, lexical class"}


def subset(partition, classes):
    require(partition.name in ("train", "validation"), "Test role forbidden")
    require(len(classes) == len(set(classes)) == 4 and set(classes).issubset(CLASSES), "Expected four original classes")
    selected = np.flatnonzero(np.isin(partition.y, classes))
    x, y = partition.X[selected].copy(), partition.y[selected].copy()
    x.setflags(write=False)
    y.setflags(write=False)
    result = Partition(partition.name, x, y, tuple(partition.image_paths[i] for i in selected),
                       tuple(partition.hashes[i] for i in selected))
    check_partition(result, partition.name, classes)
    return result


def compare_models(train, classes):
    check_partition(train, "train", classes)
    reports = {family: oof_predictions(train, family, classes) for family in ("svm", "forest")}
    require([f["reserved_indices"] for f in reports["svm"]["folds"]]
            == [f["reserved_indices"] for f in reports["forest"]["folds"]], "Different model folds")
    summary = {}
    for family, result in reports.items():
        summary[family] = {metric: {"mean": float(np.mean([f["metrics"][metric] for f in result["folds"]])),
                                    "std": float(np.std([f["metrics"][metric] for f in result["folds"]], ddof=1))}
                           for metric in result["oof"]["metrics"]}
    winner = min(summary, key=lambda f: (-summary[f]["accuracy"]["mean"],
                                         -summary[f]["f1_macro"]["mean"],
                                         summary[f]["accuracy"]["std"], f))
    return {"models": reports, "summary": summary, "winner": winner,
            "selection_rule": "mean accuracy descending, mean macro F1 descending, accuracy SD ascending, lexical family"}


def fit_and_validate(train, validation, classes, family):
    check_partition(train, "train", classes)
    check_partition(validation, "validation", classes)
    require(not set(train.hashes) & set(validation.hashes), "Train/Validation leakage")
    model = pipeline_for(family).fit(train.X, train.y)
    result = evaluate(validation.y, model.predict(validation.X), classes)
    result.update({"family": family, "fit_samples": len(train.y),
                   "scaler_samples_seen": int(model.named_steps["scaler"].n_samples_seen_) if family == "svm" else None,
                   "validation_is_development": True, "validation_predict_calls": 1,
                   "decision": "A_above_70" if result["metrics"]["accuracy"] > .70 else "B_at_or_below_70"})
    return model, result
