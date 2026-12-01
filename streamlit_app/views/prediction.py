from html import escape

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from streamlit_app import ui
from streamlit_app.config import MODELS, BLUE
from streamlit_app.services.prediction_service import model_status, predict


def render():
    ui.header("Classification interactive", "Une inférence réelle avec les pipelines historiques disponibles, sans entraînement et sans nouvelle mesure de performance.")
    a = ui.image_analysis()
    choice = st.selectbox("Protocole d'inférence", list(MODELS), format_func=lambda key: MODELS[key]["label"], key="prediction_model")
    if choice == "svm4":
        st.caption("Classes du véritable modèle à quatre classes : knitted · cracked · striped · fibrous. Il ne remplace pas le modèle de référence.")
    status = model_status(choice)
    left, right = st.columns([1, 1.45])
    with left:
        st.image(a["rgb"], caption="Image analysée · dimensions natives", width="stretch")
        st.caption("72 caractéristiques → scaler historique → SVM historique. Aucun ajustement dans l'application.")
    with right:
        ui.note("La prédiction d'une image importée est une démonstration qualitative et ne constitue pas une nouvelle mesure d'accuracy. Aucune vérité terrain n'est supposée pour l'exemple synthétique.")
        if not status["available"]:
            st.warning("Inférence indisponible : "+status["reason"])
        if st.button("Lancer la prédiction", type="primary", disabled=not status["available"], icon=":material/play_arrow:"):
            try:
                result = predict(a["vector"], choice, a["columns"])
                st.session_state["prediction_result"] = {**result, "image_sha": a["sha256"], "model_id": choice}
            except Exception as error:
                st.error("La prédiction n'a pas pu être réalisée : "+str(error))
        result = st.session_state.get("prediction_result")
        if result and result["image_sha"] == a["sha256"] and result["model_id"] == choice:
            st.html('<div class="prediction-result"><small>Classe prédite · '+escape(result["model"])+'</small><strong>'+escape(result["label"])+'</strong></div>')
            frame = pd.DataFrame({"Classe": result["classes"], "Score de décision OVR": result["scores"]})
            fig, ax = plt.subplots(figsize=(7, 3.2), layout="constrained")
            ax.barh(frame.Classe, frame["Score de décision OVR"], color=BLUE)
            ax.set_xlabel("Score OVR — sans unité probabiliste")
            ax.axvline(0, color="#45566B", linewidth=.7)
            ui.show_plot(fig)
            st.caption("Scores multiclasses OVR : votes et marges transformées, non calibrés. Ce ne sont pas des probabilités fiables, ni des scores comparables entre modèles. La classe affichée vient de predict, pas d'une conversion en pourcentage.")
            with st.expander("Scores et traçabilité du modèle"):
                st.dataframe(frame, hide_index=True)
                st.code(result["model_sha256"], language=None)
    st.info("Forêt aléatoire : rapports historiques disponibles, mais aucun artefact d'inférence sauvegardé. Aucun modèle de remplacement n'est entraîné.")
