"""Tests de vues avec AppTest, sans images Test ni évaluation historique."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg", force=True)
import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from streamlit_app import charts

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("page", ["dashboard", "dataset", "processing", "glcm", "features", "prediction", "evaluation", "about"])
def test_all_views_render_without_exception(page):
    at = AppTest.from_string(f"from streamlit_app.views.{page} import render\nrender()")
    at.run(timeout=60)
    assert not at.exception, [x.message for x in at.exception]
    assert len(at.title) == 1


def test_entrypoint_navigation_theme_and_no_automatic_prediction():
    at = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    assert not at.exception, [x.message for x in at.exception]
    assert at.title[0].value == "GLCM Texture Analyzer"
    assert "prediction_result" not in at.session_state


def test_glcm_controls_keep_normalization_and_offsets():
    at = AppTest.from_string("from streamlit_app.views.glcm import render\nrender()").run(timeout=60)
    at.selectbox(key="glcm_distance").set_value(2)
    at.selectbox(key="glcm_angle").set_value(45)
    at.run(timeout=60)
    assert not at.exception
    assert any(m.value == "1.000000" for m in at.metric)


def test_historical_evaluation_switches_without_training(monkeypatch):
    from sklearn.pipeline import Pipeline
    def forbidden(*args, **kwargs): raise AssertionError("Historical evaluation pages must not fit/predict")
    monkeypatch.setattr(Pipeline, "fit", forbidden)
    monkeypatch.setattr(Pipeline, "predict", forbidden)
    at = AppTest.from_string("from streamlit_app.views.evaluation import render\nrender()").run(timeout=60)
    at.segmented_control(key="evaluation_phase").set_value("Sélection · phase 07").run(timeout=60)
    assert not at.exception
    at.segmented_control(key="evaluation_phase").set_value("4 classes · phase 08").run(timeout=60)
    assert not at.exception
    assert any(m.value == "62,50 %" for m in at.metric)


def test_prediction_is_explicit_and_qualitative():
    at = AppTest.from_string("from streamlit_app.views.prediction import render\nrender()").run(timeout=60)
    assert "prediction_result" not in at.session_state
    button = at.button[0]
    if button.disabled:
        pytest.skip("Artefact local absent : inférence explicitement indisponible.")
    button.click().run(timeout=60)
    assert not at.exception
    assert at.session_state["prediction_result"]["label"] in at.session_state["prediction_result"]["classes"]


def test_chart_functions_preserve_inputs_and_axes():
    import matplotlib.pyplot as plt
    matrix = np.eye(16)/16
    before = matrix.copy()
    fig = charts.heatmap(matrix, "Exemple pédagogique")
    assert fig.axes[0].get_xlabel() == "Niveau voisin j"
    assert np.array_equal(matrix, before)
    plt.close(fig)
    fig = charts.comparison({"Exemple": {"accuracy": .5}}, ["accuracy"], ["Exactitude"], "Exemple")
    assert fig.axes[0].get_ylim() == (0, 1)
    plt.close(fig)
