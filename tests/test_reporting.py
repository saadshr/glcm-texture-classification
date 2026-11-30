"""Read-only, reproducible report rendering with PNG metadata verification."""

import json
from pathlib import Path

import matplotlib
import numpy as np
import pytest
from PIL import Image
from sklearn.pipeline import Pipeline

matplotlib.use("Agg",force=True)

from glcm_texture.classification import evaluate_predictions, write_json_exclusive
from glcm_texture.reporting import FIGURES, _confusion, _export, generate_figures
from scripts.create_leakage_free_splits import CLASSES, hash_file

ROOT=Path(__file__).resolve().parents[1]


@pytest.fixture
def report_sources(tmp_path):
    root=tmp_path/"project"
    y=np.repeat(CLASSES,2)
    svm={**evaluate_predictions(y,y),"candidate_id":"svm_synthetic","family":"svm_rbf"}
    forest={**evaluate_predictions(y,np.roll(y,1)),"candidate_id":"rf_synthetic","family":"random_forest"}
    validation={"selected":svm,"best_by_model":{"svm_rbf":svm,"random_forest":forest},
                "audit":{"split_counts":dict.fromkeys(("train","validation","test"),16),
                         "class_split_counts":{c:dict.fromkeys(("train","validation","test"),2) for c in CLASSES}}}
    path=root/"docs/results/06_classification/validation.json"
    write_json_exclusive(path,validation)
    final={**evaluate_predictions(y,np.roll(y,2)),"selected_candidate":"svm_synthetic",
           "selected_family":"svm_rbf","validation_report_sha256":hash_file(path)}
    write_json_exclusive(root/"docs/results/06_classification/test_final.json",final)
    original=json.loads((ROOT/"data/metadata/dtd_split1_integrity.json").read_text(encoding="utf-8"))
    write_json_exclusive(root/"data/metadata/dtd_split1_integrity.json",original)
    return root, tmp_path/"figures"


def test_all_figures_render_at_300_dpi_without_fitting_or_predicting(report_sources,monkeypatch):
    root,output=report_sources
    def forbidden(*args,**kwargs):
        raise AssertionError("Rendering must not train or predict")
    monkeypatch.setattr(Pipeline,"fit",forbidden)
    monkeypatch.setattr(Pipeline,"predict",forbidden)
    manifest=generate_figures(root,output)
    assert tuple(item["path"] for item in manifest["figures"]) == FIGURES
    assert len(manifest["figures"]) == 11
    assert sum(item["retrospective"] for item in manifest["figures"]) == 4
    for item in manifest["figures"]:
        path=output/item["path"]
        assert hash_file(path) == item["sha256"]
        with Image.open(path) as image:
            assert image.format == "PNG" and image.width >= 2000 and image.height >= 1000
            assert all(abs(dpi-300)<1 for dpi in image.info["dpi"])
    first=output/FIGURES[0]
    before=first.read_bytes()
    with pytest.raises(FileExistsError):
        generate_figures(root,output)
    assert first.read_bytes() == before


def test_confusion_figure_export_is_byte_reproducible(tmp_path):
    y=np.repeat(CLASSES,2)
    report=evaluate_predictions(y,y)
    first=_export(_confusion(report,"Exemple synthétique",2),tmp_path/"a.png")
    second=_export(_confusion(report,"Exemple synthétique",2),tmp_path/"b.png")
    assert first == second


def test_unrelated_validation_and_test_results_are_rejected(report_sources):
    root,output=report_sources
    path=root/"docs/results/06_classification/test_final.json"
    report=json.loads(path.read_text(encoding="utf-8"))
    report["validation_report_sha256"]="0"*64
    path.write_text(json.dumps(report),encoding="utf-8")
    with pytest.raises(ValueError,match="Unrelated"):
        generate_figures(root,output)
    assert not output.exists()
