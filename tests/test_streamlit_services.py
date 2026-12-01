"""Services de démonstration : aucune image Test réelle ni apprentissage."""

import hashlib
import io

import cv2
import numpy as np
import pytest
from PIL import Image
from sklearn.pipeline import Pipeline

from glcm_texture import compute_glcm, extract_glcm_features, to_grayscale
from glcm_texture.features import FEATURE_COLUMNS
from streamlit_app.services import data_service as ds, image_service as im, prediction_service as ps


def png(array):
    out = io.BytesIO()
    Image.fromarray(array).save(out, format="PNG")
    return out.getvalue()


def test_memory_decode_bgr_rgb_and_existing_pipeline():
    rgb = np.zeros((8, 8, 3), np.uint8)
    rgb[:, :, 0] = 255
    content = png(rgb)
    bgr = im.decode_upload(content, "rouge.PNG")
    np.testing.assert_array_equal(bgr[0, 0], [0, 0, 255])
    a = im.analyze(content, "rouge.PNG")
    np.testing.assert_array_equal(a["rgb"], rgb)
    assert np.all(a["gray"] == 76) and np.all(a["quantized"] == 4)
    np.testing.assert_array_equal(a["gray"], to_grayscale(rgb, color_order="RGB"))
    assert a["columns"] == FEATURE_COLUMNS and a["vector"].shape == (72,)
    assert a["normalized"].shape == (16, 16, 3, 4)
    np.testing.assert_allclose(a["normalized"].sum(axis=(0, 1)), 1)
    np.testing.assert_array_equal(a["vector"], extract_glcm_features(compute_glcm(a["quantized"])).ravel())


@pytest.mark.parametrize("content,name", [(b"", "vide.png"), (b"not an image", "bad.jpg"),
                                         (b"GIF89a", "bad.gif"), (b"x"*(8*1024*1024+1), "large.png")])
def test_invalid_uploads_are_explicit(content, name):
    with pytest.raises(ValueError):
        im.decode_upload(content, name)


@pytest.mark.parametrize("shape", [(3, 8, 3), (2001, 2000, 3)])
def test_invalid_dimensions_rejected_before_cv_decode(shape, monkeypatch):
    content = png(np.zeros(shape, np.uint8))
    monkeypatch.setattr(cv2, "imdecode", lambda *a: pytest.fail("Should reject before decoding"))
    with pytest.raises(ValueError, match="Dimensions"):
        im.decode_upload(content, "dimensions.png")


def test_test_hash_rejected_without_decoding(monkeypatch):
    content = im.synthetic_png()
    monkeypatch.setattr(cv2, "imdecode", lambda *a: pytest.fail("Test decoding forbidden"))
    with pytest.raises(ValueError, match="Test historique"):
        im.decode_upload(content, "reserve.png", frozenset([hashlib.sha256(content).hexdigest()]))


def test_analysis_reproducible_preserves_inputs():
    content = im.synthetic_png()
    first = im.analyze(content, "demo.png")
    second = im.analyze(content, "demo.png")
    np.testing.assert_array_equal(first["vector"], second["vector"])
    assert hashlib.sha256(content).hexdigest() == first["sha256"]
    np.testing.assert_array_equal(first["symmetric"], first["directed"]+first["directed"].swapaxes(0, 1))


def test_metadata_and_historical_reports_only():
    frame = ds.manifest()
    counts = ds.class_distribution(frame)
    assert len(frame) == 944 and len(counts) == 8
    assert counts.sum().tolist() == [315, 315, 314]
    assert len(ds.test_hashes()) == 314
    assert ds.report("test8")["evaluation_calls"] == 1
    assert ds.report("validation4")["metrics"]["accuracy"] == .625
    row = frame.loc[frame.experimental_split == "test"].iloc[0]
    with pytest.raises(ValueError, match="Train"):
        ds.preview_path(row.relative_image_path)


def test_missing_reports_and_models_are_not_invented(tmp_path):
    with pytest.raises(FileNotFoundError):
        ds.report("validation8", tmp_path)
    assert not ps.model_status("svm8", tmp_path)["available"]
    assert not ps.model_status("forest8")["available"]
    with pytest.raises(ValueError, match="inconnu"):
        ds.report("unknown")


@pytest.mark.parametrize("model_id,count", [("svm8", 8), ("svm4", 4)])
def test_real_historical_inference_on_synthetic_unlabelled_image_only(model_id, count, monkeypatch):
    status = ps.model_status(model_id)
    if not status["available"]:
        pytest.skip("Artefact local d'inférence absent ; aucune régénération autorisée.")
    def forbidden(*args, **kwargs):
        raise AssertionError("No historical fitting allowed")
    monkeypatch.setattr(Pipeline, "fit", forbidden)
    vector = im.analyze(im.synthetic_png(), "synthetique.png")["vector"]
    a = ps.predict(vector, model_id)
    b = ps.predict(vector, model_id)
    assert len(a["classes"]) == count and a["label"] in a["classes"]
    assert a["label"] == b["label"] and a["scores"].shape == (count,)
    np.testing.assert_array_equal(a["scores"], b["scores"])
    assert np.isfinite(a["scores"]).all()


def test_inference_rejects_wrong_order_and_values():
    with pytest.raises(ValueError, match="ordre"):
        ps.predict(np.ones(72), "svm8", tuple(reversed(FEATURE_COLUMNS)))
    with pytest.raises(ValueError, match="72"):
        ps.predict(np.ones(60), "svm8")
    with pytest.raises(ValueError, match="finies"):
        ps.predict(np.full(72, np.nan), "svm8")


def test_tampered_model_is_rejected_before_unpickling(tmp_path, monkeypatch):
    path = tmp_path / "data/models/06_classification/selected_pipeline.pkl"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"not a trusted historical pickle")
    monkeypatch.setattr(ps.pickle, "load", lambda *a: pytest.fail("Untrusted pickle must never be loaded"))
    with pytest.raises(ValueError, match="changé"):
        ps._load("svm8", str(tmp_path), "0"*64, ds.file_stamp(path))


def test_no_artifact_means_no_prediction(tmp_path):
    with pytest.raises(ValueError, match="absent"):
        ps.predict(np.zeros(72), "svm8", root=tmp_path)
