import numpy as np
import pandas as pd
import streamlit as st

from glcm_texture.features import FEATURE_NAMES
from streamlit_app import ui, charts
from streamlit_app.config import FEATURE_LABELS

FORMULAS = {
    "asm": (r"ASM=\sum_{i,j}P(i,j)^2", "Concentration des probabilités. L'énergie vaut √ASM et n'est pas exportée."),
    "contrast": (r"Contraste=\sum_{i,j}(i-j)^2P(i,j)", "Poids des différences de niveaux de gris entre voisins."),
    "correlation": (r"Correlation=\frac{\sum_{i,j}(i-\mu_x)(j-\mu_y)P(i,j)}{\sigma_x\sigma_y}", "Dépendance linéaire des niveaux appariés ; convention 0 si une marge est constante."),
    "variance": (r"Variance=\sum_{i,j}(i-\mu_x)^2P(i,j)", "Variance marginale des lignes, autour de μx ; pas la variance des cases de P."),
    "idm": (r"IDM=\sum_{i,j}\frac{P(i,j)}{1+(i-j)^2}", "Poids des cooccurrences proches de la diagonale principale."),
    "entropy": (r"Entropie=-\sum_{P(i,j)>0}P(i,j)\log_2P(i,j)", "Incertitude en bits ; les probabilités nulles contribuent pour zéro."),
}


def render():
    ui.header("Extraire la signature de texture", "Six descripteurs interprétables, douze configurations GLCM et un ordre de colonnes strictement conservé.")
    a = ui.image_analysis()
    left, right = st.columns(2)
    distance = left.selectbox("Distance des valeurs affichées", [1, 2, 3], key="feature_distance")
    angle = right.selectbox("Orientation des valeurs (degrés)", [0, 45, 90, 135], key="feature_angle")
    values = a["tensor"][distance-1, [0, 45, 90, 135].index(angle)]
    st.subheader("Les six descripteurs calculés")
    for row in range(2):
        for col, index in zip(st.columns(3), range(row*3, row*3+3)):
            name = FEATURE_NAMES[index]
            with col, st.container(border=True):
                st.metric(FEATURE_LABELS[name]+" · "+name.upper(), f"{values[index]:.5f}")
                st.latex(FORMULAS[name][0])
                st.caption(FORMULAS[name][1])
    st.subheader("Construire le vecteur de 72 caractéristiques")
    ui.note("6 descripteurs × 3 distances × 4 orientations = 72 valeurs. Ordre C : distance, puis orientation, puis asm / contrast / correlation / variance / idm / entropy. Aucune agrégation ni sélection n'est appliquée au SVM de référence.")
    rows = []
    for di, d in enumerate((1, 2, 3)):
        for ai, degrees in enumerate((0, 45, 90, 135)):
            for fi, name in enumerate(FEATURE_NAMES):
                index = ((di*4)+ai)*6+fi
                rows.append({"Indice": index, "Colonne historique": a["columns"][index], "Distance": d,
                             "Orientation": str(degrees)+"°", "Descripteur": name, "Valeur": float(a["tensor"][di,ai,fi])})
    frame = pd.DataFrame(rows)
    selected = st.selectbox("Descripteur à comparer", FEATURE_NAMES, format_func=lambda n: FEATURE_LABELS[n])
    filtered = frame.loc[frame.Descripteur == selected].copy()
    filtered["Configuration"] = "d"+filtered.Distance.astype(str)+" / "+filtered.Orientation
    ui.show_plot(charts.feature_values(filtered.Configuration.tolist(), filtered.Valeur.to_numpy(), FEATURE_LABELS[selected]+" · douze configurations"))
    st.dataframe(frame, hide_index=True, height=290)
    st.caption("Première colonne : asm_d1_a0 · dernière : entropy_d3_a135. Les valeurs du tableau sont celles transmises au pipeline d'inférence.")
    st.download_button("Télécharger les caractéristiques de cette image", frame.to_csv(index=False).encode("utf-8"),
                       file_name="caracteristiques_image_importee.csv", mime="text/csv")
