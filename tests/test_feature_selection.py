"""Synthetic leakage tests: no real Test feature/image is loaded."""

import hashlib
import csv
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from sklearn.base import clone
from sklearn.exceptions import NotFittedError
from sklearn.model_selection import StratifiedKFold

import glcm_texture.feature_selection as fs
from glcm_texture.classification import Partition
from glcm_texture.features import FEATURE_COLUMNS
from scripts.create_leakage_free_splits import CLASSES


@pytest.fixture
def train():
    rng = np.random.default_rng(42)
    y = np.repeat(CLASSES, 10)
    x = rng.normal(size=(80, 72)) + np.repeat(np.arange(8), 10)[:, None]/2
    names = list(FEATURE_COLUMNS)
    for a, b in fs.duplicate_pairs():
        x[:, names.index(b)] = x[:, names.index(a)]
    paths = tuple(f"synthetic/{i}" for i in range(80))
    hashes = tuple(hashlib.sha256(p.encode()).hexdigest() for p in paths)
    return Partition("train", x, y, paths, hashes)


def test_structural_exact_columns_and_preservation(train):
    before = train.X.copy()
    selector = fs.StructuralSelector().fit(train.X)
    assert selector.transform(train.X).shape == (80, 60)
    assert set(np.asarray(FEATURE_COLUMNS)[~selector.get_support()]) == {b for _, b in fs.duplicate_pairs()}
    assert len(selector.get_feature_names_out()) == 60
    np.testing.assert_array_equal(train.X, before)
    assert fs.verify_geometry()["d1_a45"] == fs.verify_geometry()["d2_a45"] == [1, 1]


def test_almost_equal_is_not_exact(train):
    x = train.X.copy()
    x[0, list(FEATURE_COLUMNS).index("asm_d2_a45")] += 1e-12
    with pytest.raises(ValueError, match="discrepancy"):
        fs.StructuralSelector().fit(x)


def test_connected_components_include_indirect_links():
    u = np.array([-1., -1, 1, 1])
    v = np.array([-1., 1, -1, 1])
    x = np.column_stack([u, 4*(.96*u+.28*v), .85*u+np.sqrt(1-.85**2)*v])
    s = fs.CorrelationSelector(feature_names=("a", "b", "c")).fit(x)
    assert abs(s.correlation_[0, 2]) < .95
    assert s.groups_ == [[0, 1, 2]]
    assert s.get_feature_names_out().tolist() == ["b"]


def test_variance_ties_use_lexical_names_and_constants_stay_singletons():
    x = np.column_stack([np.arange(8), np.arange(8), np.ones(8)])
    s = fs.CorrelationSelector(feature_names=("z", "a", "constant")).fit(x)
    assert s.get_feature_names_out().tolist() == ["a", "constant"]
    assert np.isfinite(s.correlation_).all()
    assert s.n_samples_seen_ == 8


@pytest.mark.parametrize("kind", ["A", "B", "C", "D"])
def test_pipeline_clone_scaler_and_dimensions(train, kind):
    before = train.X.copy()
    model = clone(fs.make_selection_pipeline(kind, k=10)).fit(train.X, train.y)
    r = fs.selection_record(model)
    assert model.named_steps["scaler"].n_samples_seen_ == 80
    assert model.named_steps["classifier"].n_features_in_ == r["n_features"]
    assert set(r["retained"]).isdisjoint(r["removed"])
    assert set(r["retained"]) | set(r["removed"]) == set(FEATURE_COLUMNS)
    np.testing.assert_array_equal(train.X, before)


@pytest.mark.parametrize("bad", [np.nan, np.inf])
def test_invalid_values_are_rejected(train, bad):
    x = train.X.copy()
    x[0, 0] = bad
    with pytest.raises(ValueError):
        fs.CorrelationSelector().fit(x)


def test_transform_requires_fit_and_correct_names(train):
    with pytest.raises(NotFittedError):
        fs.CorrelationSelector().transform(train.X)
    s = fs.StructuralSelector().fit(train.X)
    with pytest.raises(ValueError, match="names"):
        s.get_feature_names_out(tuple(reversed(FEATURE_COLUMNS)))
    with pytest.raises(ValueError):
        fs.CorrelationSelector(threshold=0).fit(train.X)


def test_selectors_do_not_relearn_from_holdout(train):
    s = fs.CorrelationSelector().fit(train.X[:60])
    support, corr = s.get_support(), s.correlation_.copy()
    changed = train.X[60:].copy()*100
    s.transform(changed)
    np.testing.assert_array_equal(s.get_support(), support)
    np.testing.assert_array_equal(s.correlation_, corr)
    assert s.n_samples_seen_ == 60


def test_nested_cv_same_outer_folds_no_leakage_reproducible(train, monkeypatch):
    splits = list(StratifiedKFold(2, shuffle=True, random_state=42).split(train.X, train.y))
    calls = []
    original = fs.inner_search
    def guard(x, y, k_values):
        expected = splits[len(calls)][0]
        np.testing.assert_array_equal(x, train.X[expected])
        np.testing.assert_array_equal(y, train.y[expected])
        calls.append(expected)
        return original(x, y, k_values)
    monkeypatch.setattr(fs, "inner_search", guard)
    a = fs.run_train_experiments(train, splits=splits, k_values=(10, 20))
    calls.clear()
    b = fs.run_train_experiments(train, splits=splits, k_values=(10, 20))
    assert a == b and len(calls) == 2
    assert len(a["fold_results"]) == 8
    for r in a["fold_results"]:
        assert r["scaler_samples_seen"] == r["fit_samples"] == 40
        assert r["holdout_samples"] == 40
        if r["experiment"] == "D":
            assert r["inner_search"]["selected_k"] in (10, 20)
            assert len(r["selection"]["mutual_information"]) == 72


@pytest.mark.parametrize("role", ["validation", "test"])
def test_experiment_refuses_any_non_train_partition(train, role):
    with pytest.raises(ValueError, match="train partition"):
        fs.run_train_experiments(replace(train, name=role))
    with pytest.raises(ValueError, match="train partition"):
        fs.fit_selected_on_train(replace(train, name=role), "D")


def test_validation_guard_rejects_test_role(train):
    class Forbidden:
        def predict(self, x):
            raise AssertionError("No prediction allowed")
    with pytest.raises(ValueError, match="validation partition"):
        fs.validation_check(Forbidden(), replace(train, name="test"))


def test_overlapping_cv_is_rejected(train):
    with pytest.raises(ValueError, match="Overlapping"):
        fs.run_train_experiments(train, splits=[(np.arange(40), np.arange(30, 80))])


def test_loader_never_converts_test_values_and_preserves_csv(tmp_path):
    from scripts.experiment_feature_selection import load_development_data, write_csv_exclusive
    from scripts.create_leakage_free_splits import hash_file
    from scripts.extract_features import CSV_COLUMNS
    root = Path(__file__).resolve().parents[1]
    metadata = tmp_path / "data/metadata"
    metadata.mkdir(parents=True)
    for filename in ("dtd_split1_clean_manifest.csv", "dtd_split1_clean_integrity.json"):
        (metadata / filename).write_bytes((root / "data/metadata" / filename).read_bytes())
    with (metadata / "dtd_split1_clean_manifest.csv").open(encoding="utf-8") as stream:
        source = list(csv.DictReader(stream))
    rows = []
    for r in source:
        p = tmp_path / r["relative_image_path"]
        p.parent.mkdir(parents=True, exist_ok=True)
        p.touch()  # Existence check only; never decoded by phase 07.
        rows.append({"image_path": r["relative_image_path"], "sha256": r["sha256"],
                     "label": r["class_label"], "partition": r["experimental_split"],
                     **dict.fromkeys(FEATURE_COLUMNS, "FORBIDDEN_TEST_NUMERIC" if r["experimental_split"] == "test" else "1.0")})
    csv_path = tmp_path / "data/processed/dtd_split1_features.csv"
    write_csv_exclusive(csv_path, CSV_COLUMNS, rows)
    models = tmp_path / "data/models/06_classification"
    models.mkdir(parents=True)
    (models / "selected_pipeline.pkl").write_bytes(b"synthetic-not-loaded")
    (models / "test_evaluation_once.json").write_text("{}")
    baseline = {"audit": {"feature_csv_sha256": hash_file(csv_path),
                           "manifest_sha256": hash_file(metadata / "dtd_split1_clean_manifest.csv")},
                "selected": {"parameters": {"C": 100, "gamma": .01}, "scaler_audit": {"samples_seen": 315}},
                "model_sha256": hash_file(models / "selected_pipeline.pkl")}
    path = tmp_path / "docs/results/06_classification/validation.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(baseline))
    before = csv_path.read_bytes()
    train, validation, audit = load_development_data(tmp_path)
    assert train.X.shape == validation.X.shape == (315, 72)
    assert audit["test_numeric_rows_loaded"] == 0
    assert not train.X.flags.writeable and not validation.X.flags.writeable
    assert csv_path.read_bytes() == before
    with pytest.raises(FileExistsError):
        write_csv_exclusive(csv_path, CSV_COLUMNS, rows)
    csv_path.write_bytes(before+b"\n")
    with pytest.raises(ValueError, match="fingerprint"):
        load_development_data(tmp_path)


def test_mi_is_refitted_inside_each_inner_training_fold(train, monkeypatch):
    from sklearn.feature_selection import SelectKBest
    outer_x, outer_y = train.X[:64], train.y[:64]
    # Use an evenly stratified synthetic outer sample with every class present.
    indices = np.concatenate([np.arange(c*10, c*10+8) for c in range(8)])
    outer_x, outer_y = train.X[indices], train.y[indices]
    splits = list(StratifiedKFold(3, shuffle=True, random_state=42).split(outer_x, outer_y))
    expected = [outer_x[fit] for fit, _ in splits]
    calls = []
    original = SelectKBest.fit
    def spy(self, x, y):
        assert any(np.array_equal(x, allowed) for allowed in [*expected, outer_x])
        calls.append(len(x))
        return original(self, x, y)
    monkeypatch.setattr(SelectKBest, "fit", spy)
    model, search = fs.inner_search(outer_x, outer_y, (10, 20))
    assert calls == [len(x) for x in expected]*2 + [len(outer_x)]
    assert model.named_steps["scaler"].n_samples_seen_ == 64
    assert search["selected_k"] in (10, 20)


def test_figures_use_frozen_outputs_without_fitting(tmp_path, monkeypatch):
    from PIL import Image
    from sklearn.pipeline import Pipeline
    from glcm_texture.classification import write_json_exclusive
    from scripts.plot_feature_selection import generate_figures
    def forbidden(*args, **kwargs):
        raise AssertionError("Figure rendering must not fit or predict")
    monkeypatch.setattr(Pipeline, "fit", forbidden)
    monkeypatch.setattr(Pipeline, "predict", forbidden)
    summary = {e: {**{metric: {"mean": .5, "std": .1} for metric in fs.CV_METRICS},
                    "selection_frequency": dict.fromkeys(FEATURE_COLUMNS, 15)} for e in "ABCD"}
    records = [{"experiment": e, "metrics": {"f1_macro": .5},
                "selection": {"n_features": 72, "mutual_information": dict.fromkeys(FEATURE_COLUMNS, .2)}}
               for e in "ABCD" for _ in range(15)]
    reports, output = tmp_path / "reports", tmp_path / "figures"
    write_json_exclusive(reports / "train_cv.json", {"summary": summary, "fold_results": records,
                                                     "train_correlation": np.eye(72).tolist()})
    manifest = generate_figures(reports, output)
    assert len(manifest["figures"]) == 5
    for item in manifest["figures"]:
        with Image.open(output / item["path"]) as image:
            assert image.width >= 2000
            assert all(abs(d-300)<1 for d in image.info["dpi"])
    with pytest.raises(FileExistsError):
        generate_figures(reports, output)
    before = (reports / "feature_analysis.csv").read_bytes()
    regenerated = generate_figures(reports, tmp_path / "regenerated")
    assert (reports / "feature_analysis.csv").read_bytes() == before
    assert [f["sha256"] for f in regenerated["figures"]] == [f["sha256"] for f in manifest["figures"]]
