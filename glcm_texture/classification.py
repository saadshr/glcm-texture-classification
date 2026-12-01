"""Audited fixed partitions, train-only pipelines and validation-only selection."""

import csv
import hashlib
import json
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, classification_report,
    confusion_matrix, precision_recall_fscore_support,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from .features import FEATURE_COLUMNS
from scripts.create_leakage_free_splits import CLASSES, SPLITS, hash_file
from scripts.extract_features import CSV_COLUMNS

SEED = 42
METRICS = ("accuracy", "precision_macro", "recall_macro", "f1_macro", "balanced_accuracy")


def require(condition, message):
    if not condition:
        raise ValueError(message)


@dataclass(frozen=True)
class Partition:
    name: str
    X: np.ndarray
    y: np.ndarray
    image_paths: tuple[str, ...]
    hashes: tuple[str, ...]


@dataclass(frozen=True)
class Dataset:
    train: Partition
    validation: Partition
    test: Partition
    audit: dict


@dataclass(frozen=True)
class Candidate:
    identifier: str
    family: str
    parameters: dict


def audit_feature_csv(csv_path: Path, manifest_path: Path, integrity_path: Path) -> Dataset:
    """Audit Test structurally, without any fitting, prediction or model scoring."""
    before = hash_file(csv_path)
    integrity = json.loads(integrity_path.read_text(encoding="utf-8"))
    require(hash_file(manifest_path) == integrity["manifest_sha256"], "Manifest fingerprint mismatch")
    with csv_path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        require(tuple(reader.fieldnames or ()) == CSV_COLUMNS, "Unexpected feature columns/order")
        rows = list(reader)
    with manifest_path.open(encoding="utf-8", newline="") as stream:
        manifest = list(csv.DictReader(stream))
    require(len(rows) == len(manifest) == 944, "Expected 944 images")
    require(all(None not in row and all(value not in (None, "") for value in row.values()) for row in rows),
            "Missing or malformed CSV values")
    for row, original in zip(rows, manifest):
        require((row["image_path"], row["sha256"], row["label"], row["partition"])
                == (original["relative_image_path"], original["sha256"],
                    original["class_label"], original["experimental_split"]),
                "Feature metadata differs from frozen manifest")
    require(len({r["image_path"] for r in rows}) == len({r["sha256"] for r in rows}) == 944,
            "Repeated image path or hash")
    require({r["label"] for r in rows} == set(CLASSES), "Unknown or missing classes")
    require({r["partition"] for r in rows} == set(SPLITS), "Unknown or missing partitions")
    x = np.array([[float(row[name]) for name in FEATURE_COLUMNS] for row in rows], dtype=np.float64)
    require(x.shape == (944, 72) and np.isfinite(x).all(), "Expected 944 x 72 finite values")
    counts = Counter((r["label"], r["partition"]) for r in rows)
    require({s: sum(counts[c, s] for c in CLASSES) for s in SPLITS}
            == {"train": 315, "validation": 315, "test": 314}, "Unexpected partition sizes")
    for label in CLASSES:
        require({s: counts[label, s] for s in SPLITS} == integrity["clean_class_split_counts"][label],
                "Class distribution differs from frozen manifest")
    parts = []
    for split in SPLITS:
        indices = [index for index, row in enumerate(rows) if row["partition"] == split]
        features = x[indices].copy()
        labels = np.array([rows[index]["label"] for index in indices])
        features.setflags(write=False)
        labels.setflags(write=False)
        parts.append(Partition(split, features, labels,
                               tuple(rows[i]["image_path"] for i in indices),
                               tuple(rows[i]["sha256"] for i in indices)))
    require(not any(set(a.hashes) & set(b.hashes) for i, a in enumerate(parts) for b in parts[i+1:]),
            "Hash leakage across partitions")
    require(hash_file(csv_path) == before, "Feature CSV changed during audit")
    audit = {
        "feature_csv_sha256": before, "manifest_sha256": hash_file(manifest_path),
        "rows": 944, "numeric_columns": 72, "metadata_columns": 4,
        "feature_columns": list(FEATURE_COLUMNS), "classes": list(CLASSES),
        "split_counts": {s: sum(counts[c, s] for c in CLASSES) for s in SPLITS},
        "class_split_counts": {c: {s: counts[c, s] for s in SPLITS} for c in CLASSES},
        "duplicate_numeric_vectors": len(x) - len(np.unique(x, axis=0)),
        "missing_values": 0, "nonfinite_values": 0, "duplicate_paths_or_hashes": 0,
        "cross_partition_hash_overlap": 0,
    }
    return Dataset(*parts, audit)


def predefined_candidates() -> tuple[Candidate, ...]:
    candidates = []
    for index, (c, gamma) in enumerate(product((.1, 1, 10, 100), ("scale", .01, .1)), start=1):
        candidates.append(Candidate(f"svm_{index:02}", "svm_rbf", {"C": c, "gamma": gamma}))
    for index, (depth, leaf) in enumerate(product((None, 12), (1, 2, 4)), start=1):
        candidates.append(Candidate(f"rf_{index:02}", "random_forest",
                                    {"max_depth": depth, "min_samples_leaf": leaf}))
    return tuple(candidates)


def protocol() -> dict:
    return {
        "version": 1, "seed": SEED, "fit_partition": "train",
        "selection_partition": "validation", "final_partition": "test",
        "ranking": ["f1_macro descending", "balanced_accuracy descending", "candidate_id ascending"],
        "refit_on_train_plus_validation": False, "cross_validation": False,
        "candidates": [{"candidate_id": c.identifier, "family": c.family, "parameters": c.parameters}
                       for c in predefined_candidates()],
    }


def make_pipeline(candidate: Candidate) -> Pipeline:
    if candidate.family == "svm_rbf":
        return Pipeline([("scaler", StandardScaler()),
                         ("classifier", SVC(kernel="rbf", probability=False, random_state=SEED,
                                            **candidate.parameters))])
    if candidate.family == "random_forest":
        return Pipeline([("classifier", RandomForestClassifier(
            n_estimators=200, max_features="sqrt", random_state=SEED, n_jobs=1,
            **candidate.parameters))])
    raise ValueError("Unknown model family")


def validate_partition(partition: Partition, role: str) -> None:
    require(partition.name == role, f"Expected {role} partition; refusing role substitution")
    require(partition.X.ndim == 2 and partition.X.shape == (len(partition.y), 72)
            and np.isfinite(partition.X).all(), "Expected finite features only, shape (n,72)")
    require(set(partition.y) == set(CLASSES), "Every partition must preserve all eight classes")
    require(len(partition.hashes) == len(partition.image_paths) == len(partition.y), "Invalid provenance length")
    require(len(set(partition.hashes)) == len(partition.y), "Duplicate partition hashes")


def fit_on_train(candidate: Candidate, train: Partition) -> Pipeline:
    validate_partition(train, "train")
    return make_pipeline(candidate).fit(train.X, train.y)


def evaluate_predictions(y_true, y_pred) -> dict:
    require(len(y_true) == len(y_pred) > 0, "Prediction length mismatch")
    require(set(y_true) == set(CLASSES) and set(y_pred).issubset(CLASSES), "Unknown or absent classes")
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=list(CLASSES), average="macro", zero_division=0,
    )
    metrics = dict(zip(METRICS, (float(accuracy_score(y_true, y_pred)), float(precision),
                               float(recall), float(f1), float(balanced_accuracy_score(y_true, y_pred)))))
    require(all(np.isfinite(value) and 0 <= value <= 1 for value in metrics.values()), "Invalid metrics")
    return {
        "samples": len(y_true), "metrics": metrics, "classes": list(CLASSES),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=list(CLASSES)).tolist(),
        "classification_report": classification_report(
            y_true, y_pred, labels=list(CLASSES), output_dict=True, zero_division=0,
        ),
    }


def _rank(record):
    return (-record["metrics"]["f1_macro"], -record["metrics"]["balanced_accuracy"], record["candidate_id"])


def compare_on_validation(train: Partition, validation: Partition, candidates=None):
    """No Test argument: every fit uses Train, every search score uses Validation."""
    validate_partition(train, "train")
    validate_partition(validation, "validation")
    require(not set(train.hashes) & set(validation.hashes), "Train/Validation hash leakage")
    candidates = predefined_candidates() if candidates is None else tuple(candidates)
    require(candidates and len({c.identifier for c in candidates}) == len(candidates), "Invalid candidate IDs")
    trials, best, best_pipelines = [], {}, {}
    for candidate in candidates:
        fitted = fit_on_train(candidate, train)
        evaluation = evaluate_predictions(validation.y, fitted.predict(validation.X))
        record = {**evaluation, "candidate_id": candidate.identifier, "family": candidate.family,
                  "parameters": candidate.parameters, "fit_partition": "train", "selection_partition": "validation",
                  "training_samples": len(train.y), "estimator_parameters": fitted.named_steps["classifier"].get_params()}
        if "scaler" in fitted.named_steps:
            scaler = fitted.named_steps["scaler"]
            record["scaler_audit"] = {
                "samples_seen": int(scaler.n_samples_seen_),
                "mean_sha256": hashlib.sha256(scaler.mean_.tobytes()).hexdigest(),
            }
        trials.append({key: record[key] for key in ("candidate_id", "family", "parameters", "metrics")})
        if candidate.family not in best or _rank(record) < _rank(best[candidate.family]):
            best[candidate.family], best_pipelines[candidate.family] = record, fitted
    winner = min(best.values(), key=_rank)
    return {"trials": trials, "best_by_model": best, "selected": winner,
            "selection_metric": "f1_macro"}, best_pipelines[winner["family"]]


def write_json_exclusive(path: Path, content: dict) -> None:
    encoded = (json.dumps(content, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(encoded)


def evaluate_test_once(model, test: Partition, output: Path, marker: Path, provenance: dict) -> dict:
    """One predict call, no fit; reserve the attempt before predictive evaluation."""
    validate_partition(test, "test")
    if output.exists() or marker.exists():
        raise FileExistsError("Final Test evaluation already exists or was reserved; do not rerun automatically")
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json_exclusive(marker, {"attempt_consumed": True, **provenance})
    predictions = model.predict(test.X)  # The only predictive access to real Test.
    result = {**evaluate_predictions(test.y, predictions), "partition": "test",
              "evaluation_calls": 1, **provenance}
    write_json_exclusive(output, result)
    return result
