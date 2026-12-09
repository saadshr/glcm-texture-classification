"""Composants partagés, état du laboratoire et présentation en français."""

from html import escape

import matplotlib.pyplot as plt
import streamlit as st

from streamlit_app.config import METRICS
from streamlit_app.services import data_service as ds, image_service as ims


def header(title, subtitle):
    sections = {
        "GLCM Texture Analyzer": ("OBSERVATOIRE", "Collection DTD / 944 images / 8 classes"),
        "Explorer le dataset": ("COLLECTION", "Train 315 · Validation 315 · Test réservé 314"),
        "Prétraitement de l'image": ("ATELIER IMAGE", "RGB → gris → 16 niveaux"),
        "Comprendre les matrices GLCM": ("LABORATOIRE MATRICIEL", "3 distances · 4 orientations · matrices 16 × 16"),
        "Extraire la signature de texture": ("SIGNATURE", "6 descripteurs · 12 configurations · 72 caractéristiques"),
        "Classification interactive": ("INFÉRENCE", "Artefacts historiques · déclenchement explicite"),
        "Résultats et évaluation": ("PREUVES", "Rapports archivés · protocoles distincts"),
        "Méthodologie et limites": ("CAHIER DE RECHERCHE", "Mesures / propriétés / hypothèses")}
    section, context = sections.get(title, ("RECHERCHE", "GLCM Texture Intelligence"))
    st.html('<div class="lab-eyebrow">GLCM / '+escape(section)+'</div>')
    st.title(title)
    st.html('<p class="page-intro">'+escape(subtitle)+'</p><div class="research-context">'+escape(context)+'</div>')


def note(text):
    st.html('<div class="science-note">'+escape(text)+'</div>')


def percent(value):
    return f"{100*value:.2f} %".replace(".", ",")


def metrics(values):
    with st.container(horizontal=True):
        for key, label in METRICS.items():
            st.metric(label, percent(values[key]), width="stretch")


def show_plot(fig):
    try:
        st.pyplot(fig, width="stretch")
    finally:
        plt.close(fig)


def image_analysis():
    content = st.session_state.get("upload_bytes")
    filename = st.session_state.get("upload_name", "texture_synthetique.png")
    if content is None:
        content, filename = ims.synthetic_png(), "texture_synthetique.png"
        st.caption("Exemple synthétique déterministe · aucune classe de vérité terrain · 256 × 256 pixels")
    else:
        st.caption("Image importée : "+filename+" · analyse qualitative, sans mesure d'accuracy")
    try:
        forbidden = ds.test_hashes()
        return ims.analyze(content, filename, forbidden)
    except (ValueError, OSError) as error:
        st.error(str(error))
        st.stop()


def unavailable(error):
    st.warning("Données indisponibles : "+str(error))
    st.caption("Aucune donnée n'est inventée ou téléchargée automatiquement.")
