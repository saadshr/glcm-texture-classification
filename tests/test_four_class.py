"""Synthetic checks for frozen class choice, fold roles and single Validation."""

import csv
import hashlib
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

import glcm_texture.four_class as fc
from glcm_texture.classification import Partition
from scripts.create_leakage_free_splits import CLASSES, hash_file
from scripts.extract_features import CSV_COLUMNS
from scripts.experiment_four_class import load_partition, metadata_rows
from scripts.experiment_feature_selection import write_csv_exclusive


@pytest.fixture
def train():
    y = np.repeat(CLASSES, 10)
    x = np.random.default_rng(42).normal(0, .2, (80, 72))+np.repeat(np.arange(8), 10)[:, None]*2
    paths = tuple(f"synthetic/{i}" for i in range(80))
    hashes = tuple(hashlib.sha256(p.encode()).hexdigest() for p in paths)
    return Partition("train", x, y, paths, hashes)


def test_oof_exact_coverage_scaler_and_reproducibility(train):
    before = train.X.copy()
    a = fc.oof_predictions(train, "svm", CLASSES)
    b = fc.oof_predictions(train, "svm", CLASSES)
    assert a == b
    assert len(a["predictions"]) == 80
    reserved = [i for f in a["folds"] for i in f["reserved_indices"]]
    assert sorted(reserved) == list(range(80))
    for f in a["folds"]:
        assert not set(f["fit_indices"]) & set(f["reserved_indices"])
        assert f["scaler_samples_seen"] == 64
    np.testing.assert_array_equal(train.X, before)


def test_class_ranking_rule_and_four_original_labels(train):
    report = fc.rank_classes(train)
    rows = report["ranking"]
    assert report["selected_classes"] == [r["class"] for r in rows[:4]]
    assert set(report["selected_classes"]).issubset(CLASSES)
    for r in rows:
        assert r["stability_score"] == pytest.approx(r["f1_mean"]-.5*r["f1_std"])
        assert r["support"] == 10
        assert 0 <= r["correct_oof"] <= 10
    assert rows == sorted(rows, key=lambda r: (-r["stability_score"], -r["f1_mean"], r["f1_std"], r["class"]))


def test_subset_keeps_order_values_labels_and_hashes(train):
    selected = ("banded", "dotted", "knitted", "striped")
    reduced = fc.subset(train, selected)
    indices = np.flatnonzero(np.isin(train.y, selected))
    np.testing.assert_array_equal(reduced.X, train.X[indices])
    assert reduced.image_paths == tuple(train.image_paths[i] for i in indices)
    assert len(reduced.y) == 40 and not reduced.X.flags.writeable
    assert {r["label"] for r in metadata_rows(reduced)} == set(selected)


@pytest.mark.parametrize("role", ["validation", "test"])
def test_train_operations_refuse_other_roles(train, role):
    with pytest.raises(ValueError, match="train role"):
        fc.rank_classes(replace(train, name=role))
    with pytest.raises(ValueError, match="train role"):
        fc.oof_predictions(replace(train, name=role), "svm", CLASSES)


def test_test_subset_is_forbidden(train):
    with pytest.raises(ValueError, match="Test"):
        fc.subset(replace(train, name="test"), CLASSES[:4])


def test_four_class_model_folds_identical_and_decision_train_only(train):
    reduced = fc.subset(train, CLASSES[:4])
    report = fc.compare_models(reduced, CLASSES[:4])
    a, b = report["models"].values()
    assert [f["reserved_indices"] for f in a["folds"]] == [f["reserved_indices"] for f in b["folds"]]
    expected = min(report["summary"], key=lambda f: (-report["summary"][f]["accuracy"]["mean"],
                         -report["summary"][f]["f1_macro"]["mean"], report["summary"][f]["accuracy"]["std"], f))
    assert report["winner"] == expected
    assert len(fc.pipeline_for("forest").steps) == 1
    assert fc.pipeline_for("svm").named_steps["classifier"].gamma == .01


def test_validation_one_call_and_no_train_validation_fit(train, monkeypatch):
    classes = CLASSES[:4]
    reduced = fc.subset(train, classes)
    validation = replace(reduced, name="validation", hashes=tuple("other-"+h for h in reduced.hashes))
    class Spy:
        fit_calls = 0
        predict_calls = 0
        named_steps = {}
        def fit(self, x, y):
            assert x is reduced.X and y is reduced.y
            self.fit_calls += 1
            return self
        def predict(self, x):
            assert x is validation.X
            self.predict_calls += 1
            return validation.y.copy()
    model = Spy()
    monkeypatch.setattr(fc, "pipeline_for", lambda family: model)
    _, result = fc.fit_and_validate(reduced, validation, classes, "forest")
    assert model.fit_calls == model.predict_calls == 1
    assert result["decision"] == "A_above_70"
    with pytest.raises(ValueError, match="leakage"):
        fc.fit_and_validate(reduced, replace(validation, hashes=reduced.hashes), classes, "forest")
    with pytest.raises(ValueError, match="validation role"):
        fc.fit_and_validate(reduced, replace(validation, name="test"), classes, "forest")


@pytest.mark.parametrize("bad", [np.nan, np.inf])
def test_invalid_features_rejected(train, bad):
    x = train.X.copy()
    x[0, 0] = bad
    with pytest.raises(ValueError, match="finite"):
        fc.rank_classes(replace(train, X=x))


def test_loader_ignores_forbidden_partition_values(tmp_path):
    root = Path(__file__).resolve().parents[1]
    manifest = tmp_path / "data/metadata/dtd_split1_clean_manifest.csv"
    manifest.parent.mkdir(parents=True)
    manifest.write_bytes((root / "data/metadata/dtd_split1_clean_manifest.csv").read_bytes())
    with manifest.open(encoding="utf-8") as stream:
        source = list(csv.DictReader(stream))
    rows = []
    for r in source:
        if r["experimental_split"] == "train":
            p = tmp_path / r["relative_image_path"]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.touch()
        rows.append({"image_path": r["relative_image_path"], "sha256": r["sha256"], "label": r["class_label"],
                     "partition": r["experimental_split"],
                     **dict.fromkeys(CSV_COLUMNS[4:], "1" if r["experimental_split"] == "train" else "FORBIDDEN")})
    path = tmp_path / "data/processed/dtd_split1_features.csv"
    write_csv_exclusive(path, CSV_COLUMNS, rows)
    audit = tmp_path / "docs/results/07_feature_selection/train_cv.json"
    audit.parent.mkdir(parents=True)
    audit.write_text(json.dumps({"audit": {"feature_csv_sha256": hash_file(path), "manifest_sha256": hash_file(manifest)}}))
    before = path.read_bytes()
    part, record = load_partition("train", root=tmp_path)
    assert part.X.shape == (315, 72) and record["test_numeric_rows_loaded"] == 0
    assert path.read_bytes() == before
    with pytest.raises(ValueError, match="Test"):
        load_partition("test", root=tmp_path)
    path.write_bytes(before+b"\n")
    with pytest.raises(ValueError, match="fingerprint"):
        load_partition("train", root=tmp_path)


def test_invalid_model_and_class_set(train):
    with pytest.raises(ValueError, match="Unknown"):
        fc.pipeline_for("unknown")
    with pytest.raises(ValueError, match="four"):
        fc.subset(train, CLASSES[:3])


@pytest.mark.parametrize("correct,decision", [(28, "B_at_or_below_70"), (29, "A_above_70")])
def test_seventy_percent_is_strict_threshold(train, monkeypatch, correct, decision):
    classes = CLASSES[:4]
    reduced = fc.subset(train, classes)
    validation = replace(reduced, name="validation", hashes=tuple("v"+h for h in reduced.hashes))
    predictions = validation.y.copy()
    for i in range(40-correct):
        predictions[i] = classes[(list(classes).index(str(predictions[i]))+1)%4]
    class Spy:
        named_steps = {}
        def fit(self, x, y): return self
        def predict(self, x): return predictions
    monkeypatch.setattr(fc, "pipeline_for", lambda _: Spy())
    _, result = fc.fit_and_validate(reduced, validation, classes, "forest")
    assert result["decision"] == decision


def test_failed_validation_consumes_marker_and_refuses_repeat(tmp_path, train, monkeypatch):
    import scripts.experiment_four_class as script
    from glcm_texture.classification import write_json_exclusive
    reports, local = tmp_path / "reports", tmp_path / "models"
    write_json_exclusive(reports / "class_selection.json", {"protected_sha256": {}})
    write_json_exclusive(reports / "train_comparison.json", {"class_selection_sha256": hash_file(reports / "class_selection.json"),
        "classes": list(CLASSES[:4]), "winner": "forest", "code_sha256": {}})
    reduced = fc.subset(train, CLASSES[:4])
    val = replace(reduced, name="validation", hashes=tuple("v"+h for h in reduced.hashes))
    monkeypatch.setattr(script, "REPORTS", reports)
    monkeypatch.setattr(script, "LOCAL", local)
    monkeypatch.setattr(script, "historical_state", lambda: {})
    monkeypatch.setattr(script, "load_partition", lambda role, classes: (reduced if role == "train" else val, {}))
    def failed(*args): raise RuntimeError("synthetic failure after reservation")
    monkeypatch.setattr(script, "fit_and_validate", failed)
    with pytest.raises(RuntimeError):
        script.validation_stage()
    assert (local / "validation_once.json").is_file()
    assert not (reports / "validation.json").exists()
    with pytest.raises(FileExistsError):
        script.validation_stage()


def test_report_figures_do_not_fit_or_predict(tmp_path, monkeypatch):
    from PIL import Image
    from sklearn.pipeline import Pipeline
    from glcm_texture.classification import write_json_exclusive
    from scripts.plot_four_class import generate_figures
    def forbidden(*args, **kwargs): raise AssertionError("No model call during figure rendering")
    monkeypatch.setattr(Pipeline, "fit", forbidden)
    monkeypatch.setattr(Pipeline, "predict", forbidden)
    classes = list(CLASSES[:4])
    reports, output = tmp_path / "reports", tmp_path / "figures"
    write_json_exclusive(reports / "class_selection.json", {"selected_classes": classes,
        "ranking": [{"class": c, "f1_mean": .5, "f1_std": .1, "stability_score": .45} for c in CLASSES]})
    record = {"classes": classes, "samples": 32, "confusion_matrix": (np.eye(4, dtype=int)*8).tolist()}
    write_json_exclusive(reports / "train_comparison.json", {"class_selection_sha256": hash_file(reports / "class_selection.json"),
        "classes": classes, "train_samples": 32, "train_counts": dict.fromkeys(classes, 8), "winner": "svm",
        "summary": {f: {m: {"mean": .5, "std": .1} for m in ("accuracy", "f1_macro", "balanced_accuracy")} for f in ("svm", "forest")},
        "models": {"svm": {"oof": record}}})
    write_json_exclusive(reports / "validation.json", {**record,
        "train_comparison_sha256": hash_file(reports / "train_comparison.json"), "family": "svm",
        "validation_counts": dict.fromkeys(classes, 8), "metrics": {"accuracy": .5, "f1_macro": .5}})
    baseline = tmp_path / "historical.json"
    write_json_exclusive(baseline, {"selected": {"samples": 315, "metrics": {"accuracy": .4, "f1_macro": .4}}})
    manifest = generate_figures(reports, output, baseline)
    assert len(manifest["figures"]) == 6 and len(manifest["source_sha256"]) == 4
    for f in manifest["figures"]:
        with Image.open(output / f["path"]) as image:
            assert image.width >= 2000 and all(abs(d-300)<1 for d in image.info["dpi"])
    with pytest.raises(FileExistsError):
        generate_figures(reports, output, baseline)
