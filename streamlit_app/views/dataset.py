import streamlit as st

from streamlit_app import ui, charts
from streamlit_app.services import data_service as ds
from streamlit_app.services.image_service import preview


def render():
    ui.header("Explorer le dataset", "Huit attributs perceptifs DTD, des partitions figées et des aperçus limités aux images Train.")
    frame = ds.manifest()
    with st.container(horizontal=True):
        for label, value in (("Images", len(frame)), ("Classes", frame.class_label.nunique()),
                             ("Train", 315), ("Validation", 315), ("Test réservé", 314)):
            st.metric(label, value, width="stretch")
    st.subheader("Aperçus contrôlés du Train")
    label = st.selectbox("Classe à explorer", sorted(frame.class_label.unique()), key="dataset_class")
    selected = frame.loc[(frame.class_label == label) & (frame.experimental_split == "train")].head(3)
    for col, row in zip(st.columns(3), selected.itertuples()):
        with col:
            try:
                image = preview(row.relative_image_path)
                st.image(image, caption=row.relative_image_path.split("/")[-1], width="stretch")
            except (OSError, ValueError) as error:
                st.info(str(error))
    st.caption("Aucune image Test n'est chargée. Trois aperçus maximum ; images sources jamais modifiées.")
    st.subheader("Distribution par classe et partition")
    table = ds.class_distribution(frame).rename(columns={"train": "Train", "validation": "Validation", "test": "Test"})
    ui.show_plot(charts.distribution(ds.class_distribution(frame)))
    st.caption("dotted : 35/35/34 ; les sept autres classes : 40/40/40. Aucun rééquilibrage par l'application.")
    st.subheader("Métadonnées de développement")
    split = st.segmented_control("Partition affichée", ["Train", "Validation"], default="Train", key="metadata_split")
    filtered = frame.loc[(frame.class_label == label) & (frame.experimental_split == split.lower()),
                         ["relative_image_path", "class_label", "experimental_split", "width", "height"]]
    st.dataframe(filtered.rename(columns={"relative_image_path": "Chemin relatif", "class_label": "Classe",
                  "experimental_split": "Partition", "width": "Largeur", "height": "Hauteur"}), hide_index=True, height=250)
    ui.note("Le manifeste officiel initial conserve 960 chemins, 16 paires dupliquées dont 8 inter-partitions. Le manifeste expérimental conserve 944 contenus uniques ; l'indépendance des quasi-doublons n'est pas démontrée.")
