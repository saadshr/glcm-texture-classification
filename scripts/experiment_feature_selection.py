"""Exclusive Phase-07 stages: Train CV, frozen winner Validation, report figures."""

import argparse
import csv
import hashlib
import io
import json
import pickle
import platform
from collections import Counter
from pathlib import Path

import numpy as np
import sklearn
from sklearn.pipeline import Pipeline

from glcm_texture.classification import Partition, require, write_json_exclusive
from glcm_texture.feature_selection import (
    CorrelationSelector, StructuralSelector, fit_selected_on_train, run_train_experiments,
    selection_record, validation_check, verify_geometry,
)
from glcm_texture.features import FEATURE_COLUMNS
from scripts.create_leakage_free_splits import CLASSES, hash_file
from scripts.extract_features import CSV_COLUMNS

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "docs/results/07_feature_selection"
LOCAL = ROOT / "data/models/07_feature_selection"
FIGURES = ROOT / "docs/screenshots/07_feature_selection"


def code_fingerprint(path):
    """Ignore checkout newline conversion for Python/Markdown provenance."""
    return hashlib.sha256(Path(path).read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def load_development_data(root=ROOT):
    """Read metadata for audit; never convert or return Test feature values.

    Hashing the whole existing CSV is an integrity check, not an analysis of
    Test. Exact-duplicate audit is explicitly restricted to Train+Validation.
    """
    root = Path(root)
    feature_path = root / "data/processed/dtd_split1_features.csv"
    manifest_path = root / "data/metadata/dtd_split1_clean_manifest.csv"
    integrity_path = root / "data/metadata/dtd_split1_clean_integrity.json"
    historical = root / "docs/results/06_classification/validation.json"
    for path in (feature_path, manifest_path, integrity_path, historical,
                 root / "data/models/06_classification/selected_pipeline.pkl",
                 root / "data/models/06_classification/test_evaluation_once.json"):
        if not path.is_file():
            raise FileNotFoundError(f"Missing protected artifact: {path}")
    baseline = json.loads(historical.read_text(encoding="utf-8"))
    integrity = json.loads(integrity_path.read_text(encoding="utf-8"))
    require(hash_file(feature_path) == baseline["audit"]["feature_csv_sha256"], "Feature CSV fingerprint mismatch")
    require(hash_file(manifest_path) == integrity["manifest_sha256"] == baseline["audit"]["manifest_sha256"],
            "Manifest fingerprint mismatch")
    require(baseline["selected"]["parameters"] == {"C": 100, "gamma": 0.01}, "Unexpected phase-06 baseline")
    require(baseline["selected"]["scaler_audit"]["samples_seen"] == 315, "Historical scaler not Train-only")
    require(hash_file(root / "data/models/06_classification/selected_pipeline.pkl") == baseline["model_sha256"],
            "Historical model fingerprint mismatch")
    with manifest_path.open(encoding="utf-8", newline="") as stream:
        manifest = list(csv.DictReader(stream))
    buckets = {split: [] for split in ("train", "validation")}
    counts = Counter()
    paths, hashes = set(), set()
    with feature_path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        require(tuple(reader.fieldnames or ()) == CSV_COLUMNS, "Invalid feature order/schema")
        index = 0
        for index, row in enumerate(reader, start=1):
            require(index <= len(manifest), "Too many CSV rows")
            original = manifest[index-1]
            require((row["image_path"], row["sha256"], row["label"], row["partition"])
                    == (original["relative_image_path"], original["sha256"], original["class_label"], original["experimental_split"]),
                    "Metadata differs from manifest")
            require(row["image_path"] not in paths and row["sha256"] not in hashes, "Duplicate image metadata")
            paths.add(row["image_path"])
            hashes.add(row["sha256"])
            require((root / row["image_path"]).is_file(), "Dataset image missing")
            counts[row["label"], row["partition"]] += 1
            if row["partition"] == "test":
                continue  # Do not parse, retain, transform, fit or score Test features.
            require(row["partition"] in buckets, "Unknown partition")
            values = np.asarray([float(row[name]) for name in FEATURE_COLUMNS])
            require(np.isfinite(values).all(), "Non-finite development feature")
            buckets[row["partition"]].append((values, row))
    require(index == len(manifest) == 944, "Expected 944 metadata rows")
    require({c for c, _ in counts} == set(CLASSES), "Unexpected classes")
    require({s: sum(n for (c, p), n in counts.items() if p == s) for s in ("train", "validation", "test")}
            == {"train": 315, "validation": 315, "test": 314}, "Wrong split counts")
    for label in CLASSES:
        require({s: counts[label, s] for s in ("train", "validation", "test")}
                == integrity["clean_class_split_counts"][label], "Class counts changed")
    parts = []
    for split, rows in buckets.items():
        x = np.stack([values for values, _ in rows])
        y = np.array([r["label"] for _, r in rows])
        x.setflags(write=False)
        y.setflags(write=False)
        parts.append(Partition(split, x, y, tuple(r["image_path"] for _, r in rows),
                               tuple(r["sha256"] for _, r in rows)))
    return *parts, {"feature_csv_sha256": hash_file(feature_path), "manifest_sha256": hash_file(manifest_path),
                    "metadata_rows": 944, "feature_columns": list(FEATURE_COLUMNS),
                    "split_counts": {"train": 315, "validation": 315, "test": 314},
                    "duplicate_audit_scope": "Train+Validation only (630 rows), per user clarification",
                    "test_numeric_rows_loaded": 0, "test_predictions": 0}


def write_csv_exclusive(path, columns, rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(buffer.getvalue().encode("utf-8"))


def protected_state():
    """Source fingerprints; no image decoding or Test feature analysis."""
    files = list((ROOT / "data/metadata").glob("*"))
    files += list((ROOT / "docs/results/06_classification").glob("*.json"))
    files += list((ROOT / "data/models/06_classification").glob("*"))
    files += [ROOT / "data/processed/dtd_split1_features.csv"]
    return {str(p.relative_to(ROOT)).replace("\\", "/"): hash_file(p) for p in files if p.is_file()}


def run_cv():
    for path in (REPORTS, LOCAL, FIGURES):
        if path.exists():
            raise FileExistsError(f"Refusing existing phase-07 output: {path}")
    train, validation, audit = load_development_data()
    protected = protected_state()
    offsets = verify_geometry()
    structural = StructuralSelector().fit(np.vstack([train.X, validation.X]))
    # Empirical check only. Selection B is prescribed by displacement geometry.
    result = run_train_experiments(train, progress=lambda i, n: print(f"Train outer fold {i}/{n} complete", flush=True))
    correlation = CorrelationSelector().fit(train.X)
    result.update({"audit": audit, "offsets": offsets,
                   "structural_removed": np.asarray(FEATURE_COLUMNS)[~structural.get_support()].tolist(),
                   "train_correlation": correlation.correlation_.tolist(),
                   "train_correlation_selection": selection_record(Pipeline([('selection', correlation)])),
                   "protected_sha256": protected, "python_version": platform.python_version(),
                   "sklearn_version": sklearn.__version__, "std_ddof": 1,
                   "code_sha256": {p: code_fingerprint(ROOT / p) for p in ("glcm_texture/feature_selection.py", "scripts/experiment_feature_selection.py", "docs/phase07_protocol.md")}})
    require(protected_state() == protected, "Protected artifacts changed")
    write_json_exclusive(REPORTS / "train_cv.json", result)
    rows = [{"experiment": e, "fold": r["fold"], "n_features": r["selection"]["n_features"],
             **{key: r["metrics"][key] for key in ("f1_macro", "accuracy", "balanced_accuracy")}}
            for e in "ABCD" for r in result["fold_results"] if r["experiment"] == e]
    write_csv_exclusive(REPORTS / "outer_fold_metrics.csv", tuple(rows[0]), rows)
    comparison = [{"experiment": e, "feature_count_min": min(s["feature_counts"]),
                   "feature_count_max": max(s["feature_counts"]),
                   **{f"{key}_{stat}": s[key][stat] for key in ("f1_macro", "accuracy", "balanced_accuracy") for stat in ("mean", "std")}}
                  for e, s in result["summary"].items()]
    write_csv_exclusive(REPORTS / "comparison.csv", tuple(comparison[0]), comparison)
    print(json.dumps({"winner": result["winner"], "summary": result["summary"]}, ensure_ascii=False))


def run_validation():
    if LOCAL.exists() or (REPORTS / "validation.json").exists():
        raise FileExistsError("Phase-07 Validation outputs already exist")
    result = json.loads((REPORTS / "train_cv.json").read_text(encoding="utf-8"))
    for p, sha in result["code_sha256"].items():
        require(code_fingerprint(ROOT / p) == sha, "Protocol/code changed since Train CV")
    require(protected_state() == result["protected_sha256"], "Protected artifacts changed")
    train, validation, audit = load_development_data()
    require(audit == result["audit"], "Data changed since CV")
    model, inner = fit_selected_on_train(train, result["winner"])
    evaluation = validation_check(model, validation)
    LOCAL.mkdir(parents=True)
    with (LOCAL / "selected_pipeline.pkl").open("xb") as stream:
        pickle.dump(model, stream, protocol=5)
    report = {**evaluation, "experiment": result["winner"], "selection": selection_record(model),
              "inner_search_full_train": inner, "fit_partition": "train", "evaluation_partition": "validation",
              "validation_reused_for_development": True, "test_accessed_for_prediction_or_selection": False,
              "train_cv_sha256": hash_file(REPORTS / "train_cv.json"),
              "model_sha256": hash_file(LOCAL / "selected_pipeline.pkl")}
    require(protected_state() == result["protected_sha256"], "Protected artifacts changed")
    write_json_exclusive(REPORTS / "validation.json", report)
    print(json.dumps({"winner": result["winner"], "validation_metrics": report["metrics"],
                      "n_features": report["selection"]["n_features"]}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, choices=("cv", "validation", "figures"))
    args = parser.parse_args()
    if args.stage == "cv":
        run_cv()
    elif args.stage == "validation":
        run_validation()
    else:
        from scripts.plot_feature_selection import generate_figures
        generate_figures(REPORTS, FIGURES)


if __name__ == "__main__":
    main()
