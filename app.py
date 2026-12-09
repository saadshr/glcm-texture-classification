"""Point d'entrée de GLCM Texture Analyzer : streamlit run app.py."""

import streamlit as st

from streamlit_app.config import ROOT
from streamlit_app.views import dashboard, dataset, processing, glcm, features, prediction, evaluation, about
from streamlit_app.ui import unavailable

st.set_page_config(page_title="GLCM Texture Analyzer", page_icon=":material/grid_on:", layout="wide")
st.html("<style>"+(ROOT / "streamlit_app/styles/theme.css").read_text(encoding="utf-8")+"</style>")

definitions = [
    ("accueil", "Tableau de bord", "dashboard", dashboard.render),
    ("dataset", "Dataset", "database", dataset.render),
    ("traitement", "Prétraitement", "image", processing.render),
    ("glcm", "Matrices GLCM", "grid_on", glcm.render),
    ("caracteristiques", "Caractéristiques", "analytics", features.render),
    ("classification", "Classification", "category", prediction.render),
    ("evaluation", "Résultats historiques", "query_stats", evaluation.render),
    ("methodologie", "Méthodologie et limites", "school", about.render),
]
pages = {path: st.Page(fn, title=title, url_path=path, default=(index == 0))
         for index, (path, title, icon, fn) in enumerate(definitions)}
selected = st.navigation(list(pages.values()), position="hidden")
st.session_state["_routes"] = pages
with st.sidebar:
    st.html('<div class="lab-symbol">▦</div><div class="app-brand">GLCM<span>Texture Intelligence / Laboratory</span></div>')
    st.caption("COLLECTION / EXPÉRIMENTATION / PREUVES")
    for index, (path, title, icon, fn) in enumerate(definitions):
        if index in (0, 2, 5):
            st.caption({0: "01 — COLLECTION", 2: "02 — ANALYSE", 5: "03 — INTERPRÉTATION"}[index])
        st.page_link(pages[path], label=title, icon=":material/"+icon+":")
    st.space("small")
    st.markdown("**Image du laboratoire**")
    uploaded = st.file_uploader("Importer une image", type=["jpg", "jpeg", "png"], key="image_upload",
                                help="JPG, JPEG ou PNG · 8 Mio maximum · 4 millions de pixels. Les images identiques au Test historique sont bloquées.")
    st.caption("Choisir un fichier JPG ou PNG. Sans import, une texture synthétique pédagogique est utilisée.")
    if uploaded is not None:
        st.session_state["upload_bytes"] = uploaded.getvalue()
        st.session_state["upload_name"] = uploaded.name
    else:
        st.session_state.pop("upload_bytes", None)
        st.session_state.pop("upload_name", None)
    st.space("small")
    st.caption("16 niveaux · 12 GLCM · 72 valeurs\n\nLecture seule des expériences historiques. Aucune évaluation Test dans l'application.")

try:
    selected.run()
except (FileNotFoundError, ValueError, KeyError) as error:
    unavailable(error)
