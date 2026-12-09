import pandas as pd
import streamlit as st

from streamlit_app import charts, ui
from streamlit_app.services import data_service as ds


def render():
    ui.header("GLCM Texture Analyzer", "Analyse et classification intelligente des textures par matrices de cooccurrence.")
    st.html('<div class="research-hero"><div><span class="lab-eyebrow">TEXTURE INTELLIGENCE / DTD</span><h2>Lire la matière.<br>Mesurer ses structures.</h2><p>Un espace de recherche pour passer du pixel à une signature de texture interprétable.</p></div><div class="matrix-mark" aria-label="Symbole graphique matriciel, illustration">'+''.join('<i></i>' for _ in range(36))+'</div></div>')
    with st.container(horizontal=True):
        for label, value in (("Images uniques", "944"), ("Classes DTD", "8"), ("Caractéristiques", "72"),
                             ("Niveaux quantifiés", "16"), ("Descripteurs", "6")):
            st.metric(label, value, width="stretch")
    st.subheader("Le protocole, en six étapes")
    st.html('<div class="pipeline">'+''.join('<div><strong>'+a+'</strong><small>'+b+'</small></div>' for a, b in
        [("Image RGB", "lecture OpenCV"), ("Niveaux de gris", "conversion BGR explicite"),
         ("Quantification", "16 niveaux fixes"), ("GLCM", "12 configurations"),
         ("Caractéristiques", "6 × 3 × 4 = 72"), ("Classification", "SVM historique")])+'</div>')
    left, right = st.columns([1.35, 1])
    with left:
        st.subheader("Référence historique à huit classes")
        test = ds.report("test8")
        a, b = st.columns(2)
        a.metric("Exactitude · Test historique", ui.percent(test["metrics"]["accuracy"]))
        b.metric("F1 macro · Test historique", ui.percent(test["metrics"]["f1_macro"]))
        ui.note("Évaluation finale historique : 314 images, un seul modèle SVM retenu. L'application lit le rapport et ne relance jamais cette évaluation.")
        val = ds.report("validation8")["best_by_model"]
        st.markdown("**Comparaison historique sur Validation**")
        st.dataframe(pd.DataFrame([
            {"Modèle": name, "Exactitude": ui.percent(record["metrics"]["accuracy"]), "F1 macro": ui.percent(record["metrics"]["f1_macro"])}
            for name, record in (("SVM RBF", val["svm_rbf"]), ("Forêt aléatoire", val["random_forest"]))
        ]), hide_index=True, height=110)
    with right:
        st.subheader("Un dataset préparé et audité")
        distribution = ds.class_distribution(ds.manifest())
        table = distribution.copy()
        table["Total"] = table.sum(axis=1)
        table.index.name = "Classe"
        table = table.rename(columns={"train": "Train", "validation": "Validation", "test": "Test"})
        st.dataframe(table, height=360)
        st.caption("315 Train · 315 Validation · 314 Test. Doublons exacts séparés selon SHA-256 ; quasi-doublons non exclus.")
    for col, path, label, description in zip(st.columns(4), ["dataset", "traitement", "glcm", "evaluation"],
             ["Dataset", "Prétraitement", "Matrices GLCM", "Résultats"],
             ["Classes, effectifs et aperçus Train", "Couleurs, gris et quantification", "Paires de pixels, symétrie et normalisation", "Phases 06, 07 et 08, sans réévaluation"]):
        with col:
            routes = st.session_state.get("_routes", {})
            if path in routes:
                st.page_link(routes[path], label="Ouvrir "+label.lower())
