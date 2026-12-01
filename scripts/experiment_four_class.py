"""Frozen Train selection/comparison, then one development Validation attempt."""

import argparse
import csv
import json
import pickle
import platform
from collections import Counter
from pathlib import Path

import numpy as np
import sklearn

from glcm_texture.classification import Partition, require, write_json_exclusive
from glcm_texture.four_class import rank_classes, subset, compare_models, fit_and_validate
from scripts.create_leakage_free_splits import CLASSES, hash_file
from scripts.extract_features import CSV_COLUMNS
from scripts.experiment_feature_selection import code_fingerprint, protected_state, write_csv_exclusive

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "docs/results/08_four_class"
LOCAL = ROOT / "data/models/08_four_class"
CODE = ("glcm_texture/four_class.py", "scripts/experiment_four_class.py", "docs/phase08_four_class_protocol.md")


def historical_state():
    state = protected_state()
    for directory in (ROOT / "docs/results/07_feature_selection", ROOT / "data/models/07_feature_selection"):
        require(directory.is_dir(), f"Missing phase-07 artifacts: {directory}")
        for p in directory.iterdir():
            if p.is_file():
                state[str(p.relative_to(ROOT)).replace("\\", "/")] = hash_file(p)
    return state


def load_partition(role, classes=CLASSES, root=ROOT):
    """Only parse requested development rows; Test features are never converted."""
    require(role in ("train", "validation"), "Test role forbidden")
    require(set(classes).issubset(CLASSES) and len(classes) == len(set(classes)), "Invalid classes")
    root = Path(root)
    source = root / "data/processed/dtd_split1_features.csv"
    manifest_path = root / "data/metadata/dtd_split1_clean_manifest.csv"
    audit_path = root / "docs/results/07_feature_selection/train_cv.json"
    for path in (source, manifest_path, audit_path):
        if not path.is_file():
            raise FileNotFoundError(f"Required artifact missing: {path}")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))["audit"]
    require(hash_file(source) == audit["feature_csv_sha256"], "CSV fingerprint mismatch")
    require(hash_file(manifest_path) == audit["manifest_sha256"], "Manifest fingerprint mismatch")
    with manifest_path.open(encoding="utf-8", newline="") as stream:
        manifest = list(csv.DictReader(stream))
    values, labels, paths, hashes = [], [], [], []
    all_hashes = set()
    counts = Counter()
    with source.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        require(tuple(reader.fieldnames or ()) == CSV_COLUMNS, "Unexpected CSV columns")
        index = 0
        for index, row in enumerate(reader, start=1):
            require(index <= len(manifest), "Too many rows")
            original = manifest[index-1]
            require((row["image_path"], row["sha256"], row["label"], row["partition"])
                    == (original["relative_image_path"], original["sha256"], original["class_label"], original["experimental_split"]),
                    "Metadata differs from manifest")
            require(row["sha256"] not in all_hashes, "Repeated source hash")
            all_hashes.add(row["sha256"])
            counts[row["label"], row["partition"]] += 1
            if row["partition"] != role or row["label"] not in classes:
                continue  # No parsing of any other partition, including Test.
            x = np.asarray([float(row[n]) for n in CSV_COLUMNS[4:]], dtype=np.float64)
            require(np.isfinite(x).all(), "Invalid development features")
            require((root / row["image_path"]).is_file(), "Development image missing")
            values.append(x)
            labels.append(row["label"])
            paths.append(row["image_path"])
            hashes.append(row["sha256"])
    require(index == len(manifest) == 944, "Expected 944 metadata rows")
    require({s: sum(n for (c, split), n in counts.items() if split == s) for s in ("train", "validation", "test")}
            == {"train": 315, "validation": 315, "test": 314}, "Original partitions changed")
    require({c for c, _ in counts} == set(CLASSES), "Unexpected original classes")
    for c in CLASSES:
        expected = {"train": 35, "validation": 35, "test": 34} if c == "dotted" else dict.fromkeys(("train", "validation", "test"), 40)
        require({s: counts[c, s] for s in expected} == expected, "Class distribution changed")
    x, y = np.stack(values), np.asarray(labels)
    x.setflags(write=False)
    y.setflags(write=False)
    return Partition(role, x, y, tuple(paths), tuple(hashes)), {
        "feature_csv_sha256": hash_file(source), "manifest_sha256": hash_file(manifest_path),
        "loaded_partition": role, "numeric_rows_loaded": len(y), "test_numeric_rows_loaded": 0}


def metadata_rows(partition):
    return [{"image_path": p, "label": str(y), "partition": partition.name, "sha256": h}
            for p, y, h in zip(partition.image_paths, partition.y, partition.hashes)]


def train_stage():
    if REPORTS.exists() or LOCAL.exists():
        raise FileExistsError("Existing phase-08 outputs; refusing overwrite/research restart")
    before = historical_state()
    train, audit = load_partition("train")
    ranking = rank_classes(train)
    ranking.update({"audit": audit, "protected_sha256": before,
                    "python_version": platform.python_version(), "sklearn_version": sklearn.__version__,
                    "code_sha256": {p: code_fingerprint(ROOT / p) for p in CODE}})
    write_json_exclusive(REPORTS / "class_selection.json", ranking)
    write_csv_exclusive(REPORTS / "class_ranking.csv", tuple(ranking["ranking"][0]), ranking["ranking"])
    oof_rows = [{"image_path": p, "true_label": str(y), "predicted_label": predicted, "fold": fold,
                 "correct": int(y == predicted)}
                for p, y, predicted, fold in zip(train.image_paths, train.y, ranking["predictions"], ranking["fold_ids"])]
    write_csv_exclusive(REPORTS / "eight_class_oof_predictions.csv", tuple(oof_rows[0]), oof_rows)
    reduced = subset(train, ranking["selected_classes"])
    comparison = compare_models(reduced, ranking["selected_classes"])
    comparison.update({"classes": ranking["selected_classes"], "train_counts": dict(Counter(map(str, reduced.y))),
                       "train_samples": len(reduced.y), "class_selection_sha256": hash_file(REPORTS / "class_selection.json"),
                       "code_sha256": ranking["code_sha256"]})
    require(historical_state() == before, "Historical artifacts changed")
    write_json_exclusive(REPORTS / "train_comparison.json", comparison)
    rows = [{"family": f, **{f"{metric}_{stat}": v[stat] for metric, v in report.items() for stat in ("mean", "std")}}
            for f, report in comparison["summary"].items()]
    write_csv_exclusive(REPORTS / "model_comparison.csv", tuple(rows[0]), rows)
    rows = metadata_rows(reduced)
    write_csv_exclusive(REPORTS / "subset_train.csv", tuple(rows[0]), rows)
    print(json.dumps({"selected_classes": ranking["selected_classes"], "ranking": ranking["ranking"],
                      "summary": comparison["summary"], "winner": comparison["winner"]}, indent=2))


def validation_stage():
    if LOCAL.exists() or (REPORTS / "validation.json").exists():
        raise FileExistsError("Phase-08 Validation attempt already reserved; do not rerun")
    selection = json.loads((REPORTS / "class_selection.json").read_text(encoding="utf-8"))
    comparison = json.loads((REPORTS / "train_comparison.json").read_text(encoding="utf-8"))
    require(hash_file(REPORTS / "class_selection.json") == comparison["class_selection_sha256"], "Changed class decision")
    require(historical_state() == selection["protected_sha256"], "Historical artifacts changed")
    for p, sha in comparison["code_sha256"].items():
        require(code_fingerprint(ROOT / p) == sha, "Protocol/code changed since Train")
    classes = comparison["classes"]
    train, _ = load_partition("train", classes)
    validation, _ = load_partition("validation", classes)
    require(not set(train.hashes) & set(validation.hashes), "Train/Validation overlap")
    write_json_exclusive(LOCAL / "validation_once.json", {"attempt_consumed": True,
                         "class_selection_sha256": comparison["class_selection_sha256"],
                         "train_comparison_sha256": hash_file(REPORTS / "train_comparison.json")})
    model, result = fit_and_validate(train, validation, classes, comparison["winner"])
    with (LOCAL / "selected_pipeline.pkl").open("xb") as stream:
        pickle.dump(model, stream, protocol=5)
    result.update({"model_sha256": hash_file(LOCAL / "selected_pipeline.pkl"),
                   "train_comparison_sha256": hash_file(REPORTS / "train_comparison.json"),
                   "validation_counts": dict(Counter(map(str, validation.y))),
                   "test_numeric_rows_loaded": 0, "test_predictions": 0})
    require(historical_state() == selection["protected_sha256"], "Historical artifacts changed")
    write_json_exclusive(REPORTS / "validation.json", result)
    rows = metadata_rows(validation)
    write_csv_exclusive(REPORTS / "subset_validation.csv", tuple(rows[0]), rows)
    print(json.dumps({"classes": classes, "family": comparison["winner"], "metrics": result["metrics"],
                      "decision": result["decision"]}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("train", "validation", "figures"), required=True)
    args = parser.parse_args()
    if args.stage == "train":
        train_stage()
    elif args.stage == "validation":
        validation_stage()
    else:
        from scripts.plot_four_class import generate_figures
        generate_figures(REPORTS, ROOT / "docs/screenshots/08_four_class")


if __name__ == "__main__":
    main()
