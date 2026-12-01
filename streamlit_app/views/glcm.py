import numpy as np
import pandas as pd
import streamlit as st

from streamlit_app import charts, ui


def render():
    ui.header("Comprendre les matrices GLCM", "Compter les couples de niveaux de gris pour un déplacement spatial donné, puis symétriser et normaliser.")
    a = ui.image_analysis()
    c1, c2, c3 = st.columns([1, 1, 2])
    distance = c1.selectbox("Distance nominale", [1, 2, 3], key="glcm_distance")
    angle = c2.selectbox("Orientation (degrés)", [0, 45, 90, 135], key="glcm_angle")
    mode = c3.segmented_control("Matrice affichée", ["Orientée brute", "Symétrique", "Normalisée"], default="Normalisée", key="glcm_mode")
    di, ai = distance-1, [0, 45, 90, 135].index(angle)
    dr = int(np.round(distance*np.sin(np.deg2rad(angle))))
    dc = int(np.round(distance*np.cos(np.deg2rad(angle))))
    kind = {"Orientée brute": "directed", "Symétrique": "symmetric", "Normalisée": "normalized"}[mode or "Normalisée"]
    matrix = a[kind][:, :, di, ai]
    left, right = st.columns([1, 1.2])
    with left:
        ui.show_plot(charts.image_plot(a["quantized"], "Image quantifiée · 16 niveaux", quantized=True))
        st.markdown(f"**Déplacement effectif :** ligne `{dr:+d}`, colonne `{dc:+d}`.")
        st.caption("Lignes vers le bas, colonnes vers la droite. Les paires hors image sont ignorées, sans remplissage.")
    with right:
        ui.show_plot(charts.heatmap(matrix, f"{mode or 'Normalisée'} · d={distance}, θ={angle}°"))
    with st.container(horizontal=True):
        st.metric("Paires orientées valides", f"{int(a['directed'][:,:,di,ai].sum()):,}".replace(",", " "))
        st.metric("Somme après symétrisation", f"{int(a['symmetric'][:,:,di,ai].sum()):,}".replace(",", " "))
        st.metric("Somme normalisée", f"{a['normalized'][:,:,di,ai].sum():.6f}")
        st.metric("Dimensions", "16 × 16")
    ui.note("C(i,j) compte un pixel de référence i et son voisin j. La symétrisation calcule C + Cᵀ, y compris le doublement diagonal. Chaque matrice est divisée par sa propre somme. Les 16 niveaux possibles pour chacun des deux pixels donnent 16 × 16 cases.")
    st.subheader("Matrice complète et valeurs")
    st.dataframe(pd.DataFrame(matrix, index=pd.Index(range(16), name="i"), columns=[str(j) for j in range(16)]),
                 height=495, row_height=27,
                 column_config={str(j): st.column_config.NumberColumn(str(j), format="%.6g", width="small") for j in range(16)})
    with st.expander("Comparer les quatre directions à la même distance"):
        maximum = float(a["normalized"][:, :, di, :].max())
        for col, index, degrees in zip(st.columns(4), range(4), (0, 45, 90, 135)):
            with col:
                ui.show_plot(charts.heatmap(a["normalized"][:, :, di, index], f"θ={degrees}°", maximum=maximum))
    st.caption("Attention : à 45° et 135°, les distances nominales 1 et 2 ont le même décalage après arrondi. Le code historique est conservé ; cette redondance est étudiée en phase 07.")
