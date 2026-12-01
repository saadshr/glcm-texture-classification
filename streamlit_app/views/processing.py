import numpy as np
import streamlit as st

from streamlit_app import charts, ui


def render():
    ui.header("Prétraitement de l'image", "Observer chaque transformation sans redimensionner ni modifier les intensités utilisées pour le calcul.")
    a = ui.image_analysis()
    height, width = a["gray"].shape
    with st.container(horizontal=True):
        for label, value in (("Largeur", f"{width} px"), ("Hauteur", f"{height} px"), ("Pixels", f"{width*height:,}".replace(",", " ")),
                             ("Niveaux utilisés", str(len(np.unique(a["quantized"]))))):
            st.metric(label, value, width="stretch")
    step = st.segmented_control("Étape de prétraitement", ["Comparaison", "RGB originale", "Niveaux de gris", "Quantification"], default="Comparaison")
    if step == "Comparaison":
        for col, key, title, q in zip(st.columns(3), ("rgb", "gray", "quantized"),
                                     ("Image RGB originale", "Niveaux de gris · 0–255", "Quantification · 0–15"), (False, False, True)):
            with col:
                ui.show_plot(charts.image_plot(a[key], title, quantized=q))
        ui.note("OpenCV décode en BGR. La conversion vers RGB sert uniquement à l'affichage ; le calcul historique utilise explicitement BGR → gris.")
    elif step == "RGB originale":
        left, right = st.columns([1, 1.15])
        with left:
            st.image(a["rgb"], caption="RGB originale · trois canaux sur 8 bits", width="stretch")
        with right:
            ui.show_plot(charts.histogram(a["rgb"], "Histogrammes des trois canaux"))
            st.write("L'image conserve ses dimensions natives. L'orientation EXIF et le canal alpha sont traités comme dans le chargement historique : aucune rotation automatique, alpha ignoré.")
    elif step == "Niveaux de gris":
        left, right = st.columns(2)
        with left:
            ui.show_plot(charts.image_plot(a["gray"], "Conversion OpenCV en niveaux de gris"))
        with right:
            st.latex(r"I_{gris} \approx 0{,}299R + 0{,}587G + 0{,}114B")
            st.write("La fonction existante `to_grayscale` appelle `cv2.cvtColor`. Les calculs 8 bits comportent des arrondis entiers ; la relation affichée est une approximation pédagogique.")
            ui.show_plot(charts.histogram(a["gray"], "Distribution des niveaux de gris"))
    else:
        left, right = st.columns(2)
        with left:
            ui.show_plot(charts.image_plot(a["quantized"], "Quantification à 16 niveaux", quantized=True))
        with right:
            st.code("I_quantified = I_gray // 16", language="python")
            st.write(f"Minimum : **{a['quantized'].min()}** · maximum : **{a['quantized'].max()}** · niveaux utilisés : **{len(np.unique(a['quantized']))}/16**.")
            st.caption("L'échelle d'affichage couvre 0–15 ; les valeurs internes restent des entiers 0–15. Aucun étirement des valeurs de calcul.")
            ui.show_plot(charts.histogram(a["quantized"], "Histogramme des niveaux quantifiés", quantized=True))
