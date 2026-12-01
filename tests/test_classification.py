"""Leakage, fixed partitions, deterministic selection and one-time Test guards."""

import csv
import hashlib
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from sklearn.pipeline import Pipeline

from glcm_texture.classification import (
    Candidate, Partition, audit_feature_csv, compare_on_validation, evaluate_predictions,
    evaluate_test_once, fit_on_train, make_pipeline, predefined_candidates, protocol,
)
from glcm_texture.features import FEATURE_COLUMNS
from scripts.create_leakage_free_splits import CLASSES, hash_file
from scripts.extract_features import CSV_COLUMNS

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def audited_files(tmp_path):
    manifest = tmp_path / "manifest.csv"
    manifest.write_bytes((ROOT / "data/metadata/dtd_split1_clean_manifest.csv").read_bytes())
    integrity = tmp_path / "integrity.json"
    integrity.write_bytes((ROOT / "data/metadata/dtd_split1_clean_integrity.json").read_bytes())
    with manifest.open(newline="", encoding="utf-8") as stream:
        source = list(csv.DictReader(stream))
    rows = []
    for index, original in enumerate(source):
        rows.append({"image_path": original["relative_image_path"], "sha256": original["sha256"],
                     "label": original["class_label"], "partition": original["experimental_split"],
                     **{name: index/1000 + column/100 for column, name in enumerate(FEATURE_COLUMNS)}})
    path = tmp_path / "features.csv"
    return path, manifest, integrity, rows


def write_csv(path, rows, header=CSV_COLUMNS):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=header, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def test_audit_preserves_fixed_counts_and_excludes_all_metadata(audited_files):
    path, manifest, integrity, rows = audited_files
    write_csv(path, rows)
    before = (hash_file(path), hash_file(manifest), hash_file(integrity))
    data = audit_feature_csv(path, manifest, integrity)
    assert (data.train.X.shape, data.validation.X.shape, data.test.X.shape) == ((315,72),(315,72),(314,72))
    assert data.audit["metadata_columns"] == 4 and data.audit["duplicate_numeric_vectors"] == 0
    assert data.audit["cross_partition_hash_overlap"] == 0
    np.testing.assert_array_equal(data.train.X[0], [float(rows[0][name]) for name in FEATURE_COLUMNS])
    assert data.train.X.dtype == np.float64 and not data.train.X.flags.writeable
    assert not set(data.train.hashes) & set(data.validation.hashes)
    assert not set(data.train.hashes) & set(data.test.hashes)
    assert not set(data.validation.hashes) & set(data.test.hashes)
    assert before == (hash_file(path), hash_file(manifest), hash_file(integrity))


@pytest.mark.parametrize("field,value", [
    (FEATURE_COLUMNS[0], ""), (FEATURE_COLUMNS[0], "nan"), (FEATURE_COLUMNS[0], "inf"),
    ("label", "unknown"), ("partition", "other"), ("sha256", "0"*64),
    ("image_path", "unrelated.jpg"),
])
def test_audit_rejects_missing_infinite_or_inconsistent_values(audited_files, field, value):
    path, manifest, integrity, rows = audited_files
    rows[0][field] = value
    write_csv(path, rows)
    with pytest.raises(ValueError):
        audit_feature_csv(path, manifest, integrity)


def test_audit_rejects_reordered_features(audited_files):
    path, manifest, integrity, rows = audited_files
    header = (*CSV_COLUMNS[:4], *reversed(FEATURE_COLUMNS))
    write_csv(path, rows, header)
    with pytest.raises(ValueError, match="columns/order"):
        audit_feature_csv(path, manifest, integrity)


def test_audit_rejects_removed_rows_and_duplicate_images(audited_files):
    path, manifest, integrity, rows = audited_files
    write_csv(path, rows[:-1])
    with pytest.raises(ValueError, match="944"):
        audit_feature_csv(path, manifest, integrity)
    rows[-1] = rows[0].copy()
    write_csv(path, rows)
    with pytest.raises(ValueError):
        audit_feature_csv(path, manifest, integrity)


def test_duplicate_numeric_vectors_are_reported_not_silently_removed(audited_files):
    path, manifest, integrity, rows = audited_files
    for name in FEATURE_COLUMNS:
        rows[-1][name] = rows[0][name]
    write_csv(path, rows)
    data = audit_feature_csv(path, manifest, integrity)
    assert data.audit["duplicate_numeric_vectors"] == 1 and data.audit["rows"] == 944


def synthetic_partition(name, repeats, seed):
    rng = np.random.default_rng(seed)
    y = np.repeat(CLASSES, repeats)
    x = np.repeat(np.arange(8), repeats)[:,None]*5 + rng.normal(0,.05,(len(y),72))
    paths = tuple(f"{name}/{i}" for i in range(len(y)))
    hashes = tuple(hashlib.sha256(path.encode()).hexdigest() for path in paths)
    return Partition(name, x, y, paths, hashes)


@pytest.fixture
def small_parts():
    return (synthetic_partition("train",3,1), synthetic_partition("validation",2,2),
            synthetic_partition("test",2,3))


def small_candidates():
    return (Candidate("svm_unit","svm_rbf",{"C":1,"gamma":"scale"}),
            Candidate("rf_unit","random_forest",{"max_depth":None,"min_samples_leaf":1}))


def test_declared_search_is_fixed_at_twelve_svm_and_six_forests():
    candidates = predefined_candidates()
    assert sum(c.family == "svm_rbf" for c in candidates) == 12
    assert sum(c.family == "random_forest" for c in candidates) == 6
    assert len({c.identifier for c in candidates}) == 18
    assert protocol()["seed"] == 42 and protocol()["refit_on_train_plus_validation"] is False
    assert "scaler" in make_pipeline(candidates[0]).named_steps
    assert list(make_pipeline(candidates[-1]).named_steps) == ["classifier"]


def test_scaler_is_fit_only_on_train_and_has_exactly_72_features(small_parts):
    train, validation, _ = small_parts
    shifted_validation = validation.X + 10000
    fitted = fit_on_train(small_candidates()[0],train)
    scaler = fitted.named_steps["scaler"]
    np.testing.assert_allclose(scaler.mean_,train.X.mean(axis=0))
    assert not np.allclose(scaler.mean_,np.vstack([train.X,shifted_validation]).mean(axis=0))
    assert scaler.n_samples_seen_ == len(train.y) and scaler.n_features_in_ == 72
    assert fitted.named_steps["classifier"].n_features_in_ == 72


def test_all_fit_calls_receive_train_only_and_validation_is_not_fit(small_parts,monkeypatch):
    train, validation, _ = small_parts
    seen=[]
    original=Pipeline.fit
    def spy(self,x,y,*args,**kwargs):
        assert x is train.X and y is train.y
        seen.append(len(y))
        return original(self,x,y,*args,**kwargs)
    monkeypatch.setattr(Pipeline,"fit",spy)
    summary,_ = compare_on_validation(train,validation,small_candidates())
    assert seen == [len(train.y),len(train.y)]
    assert all(record["fit_partition"] == "train" for record in summary["best_by_model"].values())
    assert summary["selected"]["selection_partition"] == "validation"


def test_validation_selection_and_predictions_are_reproducible(small_parts):
    train, validation, _ = small_parts
    a, model_a = compare_on_validation(train,validation,small_candidates())
    b, model_b = compare_on_validation(train,validation,small_candidates())
    assert a == b
    np.testing.assert_array_equal(model_a.predict(validation.X),model_b.predict(validation.X))


def test_role_substitution_and_cross_partition_hash_leakage_are_rejected(small_parts):
    train, validation, test = small_parts
    with pytest.raises(ValueError,match="train partition"):
        fit_on_train(small_candidates()[0],test)
    with pytest.raises(ValueError,match="validation partition"):
        compare_on_validation(train,test,small_candidates())
    leaked=replace(validation,hashes=(train.hashes[0],*validation.hashes[1:]))
    with pytest.raises(ValueError,match="leakage"):
        compare_on_validation(train,leaked,small_candidates())
    with pytest.raises(ValueError,match="72"):
        fit_on_train(small_candidates()[0],replace(train,X=np.zeros((len(train.y),76))))


def test_metrics_have_analytical_perfect_and_constant_predictor_values(small_parts):
    y=small_parts[2].y
    perfect=evaluate_predictions(y,y)
    assert all(value == 1 for value in perfect["metrics"].values())
    assert np.trace(perfect["confusion_matrix"]) == len(y)
    constant=evaluate_predictions(y,np.repeat(CLASSES[0],len(y)))
    assert constant["metrics"]["accuracy"] == pytest.approx(1/8)
    assert constant["metrics"]["precision_macro"] == pytest.approx(1/64)
    assert constant["metrics"]["f1_macro"] == pytest.approx(1/36)
    assert constant["metrics"]["recall_macro"] == constant["metrics"]["balanced_accuracy"] == pytest.approx(1/8)
    assert np.array(constant["confusion_matrix"]).sum() == len(y)


def test_final_test_uses_one_predict_and_never_fit_then_refuses_repeat(small_parts,tmp_path):
    test=small_parts[2]
    class Spy:
        calls=0
        def fit(self,*args): raise AssertionError("Final evaluation must not fit")
        def predict(self,x):
            assert x is test.X
            self.calls+=1
            return test.y.copy()
    model=Spy()
    output,marker=tmp_path/"test.json",tmp_path/"once.json"
    result=evaluate_test_once(model,test,output,marker,{"selected_candidate":"unit"})
    assert model.calls == result["evaluation_calls"] == 1
    before=output.read_bytes()
    with pytest.raises(FileExistsError):
        evaluate_test_once(model,test,output,marker,{})
    assert model.calls == 1 and output.read_bytes() == before


def test_failed_final_prediction_still_consumes_attempt(small_parts,tmp_path):
    class Failing:
        def predict(self,x): raise RuntimeError("simulated interruption")
    output,marker=tmp_path/"test.json",tmp_path/"once.json"
    with pytest.raises(RuntimeError):
        evaluate_test_once(Failing(),small_parts[2],output,marker,{})
    assert marker.exists() and not output.exists()
    with pytest.raises(FileExistsError):
        evaluate_test_once(Failing(),small_parts[2],output,marker,{})
