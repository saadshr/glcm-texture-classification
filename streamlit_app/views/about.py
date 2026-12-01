import streamlit as st

from streamlit_app import ui


def render():
    ui.header("Méthodologie et limites", "Un mini-projet universitaire ENSAM : expliquer l'outil, appliquer le programme à des images et commenter les résultats mesurés.")
    left, right = st.columns([1.1, 1])
    with left:
        st.subheader("Ce que mesure la GLCM")
        st.write("Une matrice de cooccurrence décrit les relations spatiales entre niveaux de gris voisins. Six statistiques résument chacune des douze matrices. Cette représentation interprétable ne décrit pas explicitement toute la géométrie d'un motif.")
        st.subheader("Limites théoriques et méthodologiques")
        for text in ["Le passage couleur → gris élimine une information chromatique potentiellement utile.",
                     "La quantification de 256 à 16 niveaux réduit la précision des intensités.",
                     "Les distances courtes ne couvrent pas toutes les échelles de motifs ; le vecteur concaténé n'est pas invariant par rotation.",
                     "Les descripteurs globaux résument l'image entière et peuvent perdre la disposition locale des motifs.",
                     "315 images Train seulement, avec des variations d'éclairage, d'échelle et de texture.",
                     "Les SHA-256 éliminent les doublons exacts, pas les quasi-doublons ni les sources physiques communes."]:
            st.markdown("- "+text)
        ui.note("Aucune ablation de couleur ou de quantification n'a été réalisée. On ne peut pas attribuer quantitativement une part des erreurs à ces transformations.")
    with right:
        st.subheader("Constats effectivement mesurés")
        st.write("Les performances varient selon les classes. Douze colonnes sont exactement dupliquées par la géométrie des décalages. La réduction B améliore la moyenne CV mais pas le contrôle Validation ; la restriction à quatre classes n'atteint pas le seuil exploratoire de 70 %.")
        st.subheader("Pistes, pas expériences réalisées")
        st.write("Comparer prudemment quelques échelles GLCM, étudier la redondance et renforcer la validation de développement. Ces pistes ne justifient aucune nouvelle consultation du Test historique.")
        st.subheader("Architecture et technologies")
        st.write("Streamlit pilote huit vues. Trois services gèrent les métadonnées, les images et l'inférence. Le package glcm_texture reste la source des calculs. NumPy, OpenCV, scikit-image, scikit-learn, pandas, Matplotlib et Pillow sont effectivement utilisés.")
        st.caption("Les modèles sont locaux et ignorés par Git. Un clone sans artefacts conserve les rapports, le laboratoire synthétique et les explications ; l'inférence affiche alors son indisponibilité.")
    st.subheader("Références techniques")
    st.markdown("[DTD — Oxford VGG](https://www.robots.ox.ac.uk/~vgg/data/dtd/) · [GLCM — scikit-image](https://scikit-image.org/docs/0.26.x/api/skimage.feature.html#skimage.feature.graycomatrix) · [SVC — scikit-learn](https://scikit-learn.org/1.8/modules/generated/sklearn.svm.SVC.html) · [Streamlit](https://docs.streamlit.io/)")
    st.caption("DTD décrit des attributs perceptifs de texture, pas des identités de matériaux physiques. Les scores de décision ne sont pas des probabilités calibrées. Cette application est une démonstration scientifique, sans nouvelle expérience ML.")
