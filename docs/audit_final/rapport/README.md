# Collection du rapport — illustrations vérifiées

Sélection préparatoire, sans rédaction du rapport ni création de PowerPoint. Les emplacements sont indicatifs, à adapter au modèle ENSAM officiel qui n'a pas encore été fourni.

Les copies historiques restent identiques octet par octet. Les nouveaux exemples sont synthétiques et déterministes. Aucune image Test n'est ouverte. Aucun score ML n'est recalculé. Les figures nouvelles du rapport sont exportées à 300 dpi ; celles de présentation à 2560 × 1440 pixels (160 dpi). La capture conserve sa résolution native, sans lui attribuer artificiellement 300 dpi.

## Inventaire commenté

### 01_architecture_generale.png

![Architecture et flux réellement implémentés](01_architecture_generale.png)

- **Description et objectif :** Architecture et flux réellement implémentés.
- **Emplacement conseillé :** Architecture.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py), [app.py](../../../app.py), [glcm_texture/classification.py](../../../glcm_texture/classification.py), [data/metadata/dtd_split1_clean_manifest.csv](../../../data/metadata/dtd_split1_clean_manifest.csv).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Schéma explicatif nouveau, pas une capture.

### 02_distribution_dataset.png

![Effectifs des huit classes par partition](02_distribution_dataset.png)

- **Description et objectif :** Effectifs des huit classes par partition.
- **Emplacement conseillé :** Dataset.
- **Source :** [docs/screenshots/06_classification/distribution_des_classes.png](../../../docs/screenshots/06_classification/distribution_des_classes.png), [docs/screenshots/manifest_figures.json](../../../docs/screenshots/manifest_figures.json), [docs/results/06_classification/validation.json](../../../docs/results/06_classification/validation.json).
- **Nature :** figure historique sélectionnée.
- **Interprétation et limite :** Métadonnées historiques ; aucune image Test ouverte.

### 03_image_originale_rgb.png

![Texture géométrique RGB synthétique](03_image_originale_rgb.png)

- **Description et objectif :** Texture géométrique RGB synthétique.
- **Emplacement conseillé :** Prétraitement.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Exemple sans label, distinct de la texture sinusoïdale de Streamlit.

### 04_conversion_niveaux_gris.png

![Conversion RGB explicite par la fonction existante](04_conversion_niveaux_gris.png)

- **Description et objectif :** Conversion RGB explicite par la fonction existante.
- **Emplacement conseillé :** Prétraitement.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Perte chromatique établie, effet sur accuracy non mesuré.

### 05_quantification_16_niveaux.png

![Division entière des intensités par 16](05_quantification_16_niveaux.png)

- **Description et objectif :** Division entière des intensités par 16.
- **Emplacement conseillé :** Prétraitement.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Échelle 0–15 fixe ; aucun étirement ni filtre de netteté.

### 06_comptage_paires_pixels.png

![Image 4×4 et douze couples horizontaux orientés](06_comptage_paires_pixels.png)

- **Description et objectif :** Image 4×4 et douze couples horizontaux orientés.
- **Emplacement conseillé :** Construction GLCM.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Exemple synthétique ; pas encore symétrisé.

### 07_glcm_orientee.png

![Comptages de la GLCM orientée](07_glcm_orientee.png)

- **Description et objectif :** Comptages de la GLCM orientée.
- **Emplacement conseillé :** Construction GLCM.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** 16×16 complète ; seuls les niveaux 0–3 sont occupés.

### 08_glcm_symetrique.png

![C + Cᵀ, diagonale comprise](08_glcm_symetrique.png)

- **Description et objectif :** C + Cᵀ, diagonale comprise.
- **Emplacement conseillé :** Construction GLCM.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** La somme double : 12 devient 24.

### 09_glcm_normalisee.png

![Matrice symétrique divisée par sa somme](09_glcm_normalisee.png)

- **Description et objectif :** Matrice symétrique divisée par sa somme.
- **Emplacement conseillé :** Construction GLCM.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Somme unitaire par configuration, pas normalisation globale du tenseur.

### 10_comparaison_directions.png

![Quatre orientations du même exemple](10_comparaison_directions.png)

- **Description et objectif :** Quatre orientations du même exemple.
- **Emplacement conseillé :** Construction GLCM.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Zoom 0–3 explicitement indiqué ; même échelle de couleur.

### 11_six_descripteurs.png

![Formules, conventions et valeurs synthétiques](11_six_descripteurs.png)

- **Description et objectif :** Formules, conventions et valeurs synthétiques.
- **Emplacement conseillé :** Caractéristiques.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** ASM n'est pas Energy ; entropie en bits.

### 12_vecteur_72_caracteristiques.png

![Douze configurations × six valeurs, ordre stable](12_vecteur_72_caracteristiques.png)

- **Description et objectif :** Douze configurations × six valeurs, ordre stable.
- **Emplacement conseillé :** Caractéristiques.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Valeurs pédagogiques, pas les caractéristiques d'images Test.

### 13_architecture_classification.png

![Train, candidats, Validation et Test historique](13_architecture_classification.png)

- **Description et objectif :** Train, candidats, Validation et Test historique.
- **Emplacement conseillé :** Méthodologie ML.
- **Source :** [docs/results/06_classification/validation.json](../../../docs/results/06_classification/validation.json), [docs/results/06_classification/test_final.json](../../../docs/results/06_classification/test_final.json), [glcm_texture/classification.py](../../../glcm_texture/classification.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Pas de CV en phase 06 ; pas de nouvel entraînement.

### 14_comparaison_modeles.png

![Comparaison historique SVM et forêt sur Validation](14_comparaison_modeles.png)

- **Description et objectif :** Comparaison historique SVM et forêt sur Validation.
- **Emplacement conseillé :** Résultats huit classes.
- **Source :** [docs/screenshots/06_classification/comparaison_modeles_validation.png](../../../docs/screenshots/06_classification/comparaison_modeles_validation.png), [docs/screenshots/manifest_figures.json](../../../docs/screenshots/manifest_figures.json), [docs/results/06_classification/validation.json](../../../docs/results/06_classification/validation.json).
- **Nature :** figure historique sélectionnée.
- **Interprétation et limite :** Validation sert à sélectionner parmi 18 configurations.

### 15_matrice_confusion_8_classes.png

![Confusion historique du SVM sur 314 Test](15_matrice_confusion_8_classes.png)

- **Description et objectif :** Confusion historique du SVM sur 314 Test.
- **Emplacement conseillé :** Résultats huit classes.
- **Source :** [docs/screenshots/06_classification/matrice_confusion_test_final.png](../../../docs/screenshots/06_classification/matrice_confusion_test_final.png), [docs/screenshots/manifest_figures.json](../../../docs/screenshots/manifest_figures.json), [docs/results/06_classification/test_final.json](../../../docs/results/06_classification/test_final.json).
- **Nature :** figure historique sélectionnée.
- **Interprétation et limite :** Copie binaire vérifiée ; aucune nouvelle prédiction ni métrique.

### 16_comparaison_selection_caracteristiques.png

![Quatre stratégies sur les mêmes plis Train](16_comparaison_selection_caracteristiques.png)

- **Description et objectif :** Quatre stratégies sur les mêmes plis Train.
- **Emplacement conseillé :** Sélection de caractéristiques.
- **Source :** [docs/screenshots/07_feature_selection/comparaison_quatre_experiences.png](../../../docs/screenshots/07_feature_selection/comparaison_quatre_experiences.png), [docs/screenshots/07_feature_selection/manifest_figures.json](../../../docs/screenshots/07_feature_selection/manifest_figures.json), [docs/results/07_feature_selection/train_cv.json](../../../docs/results/07_feature_selection/train_cv.json).
- **Nature :** figure historique sélectionnée.
- **Interprétation et limite :** Écarts-types de plis dépendants, pas intervalles de confiance.

### 17_experience_quatre_classes.png

![SVM et forêt sur 160 Train retenus](17_experience_quatre_classes.png)

- **Description et objectif :** SVM et forêt sur 160 Train retenus.
- **Emplacement conseillé :** Expérience complémentaire.
- **Source :** [docs/screenshots/08_four_class/comparaison_modeles_train.png](../../../docs/screenshots/08_four_class/comparaison_modeles_train.png), [docs/screenshots/08_four_class/manifest_figures.json](../../../docs/screenshots/08_four_class/manifest_figures.json), [docs/results/08_four_class/train_comparison.json](../../../docs/results/08_four_class/train_comparison.json).
- **Nature :** figure historique sélectionnée.
- **Interprétation et limite :** CV conditionnelle à une sélection préalable des classes sur Train.

### 18_matrice_confusion_quatre_classes.png

![Confusion Validation quatre classes](18_matrice_confusion_quatre_classes.png)

- **Description et objectif :** Confusion Validation quatre classes.
- **Emplacement conseillé :** Expérience complémentaire.
- **Source :** [docs/screenshots/08_four_class/matrice_confusion_validation.png](../../../docs/screenshots/08_four_class/matrice_confusion_validation.png), [docs/screenshots/08_four_class/manifest_figures.json](../../../docs/screenshots/08_four_class/manifest_figures.json), [docs/results/08_four_class/validation.json](../../../docs/results/08_four_class/validation.json).
- **Nature :** figure historique sélectionnée.
- **Interprétation et limite :** Contrôle de développement réutilisé ; 100/160, seuil non atteint.

### 19_interface_streamlit.png

![Vraie capture de l'accueil Streamlit, phase 09](19_interface_streamlit.png)

- **Description et objectif :** Vraie capture de l'accueil Streamlit, phase 09.
- **Emplacement conseillé :** Implémentation Streamlit.
- **Source :** [docs/screenshots/09_streamlit/01_dashboard.png](../../../docs/screenshots/09_streamlit/01_dashboard.png), [docs/screenshots/09_streamlit/manifest_captures.json](../../../docs/screenshots/09_streamlit/manifest_captures.json), [docs/results/09_streamlit/verification.json](../../../docs/results/09_streamlit/verification.json).
- **Nature :** capture réelle historique sélectionnée.
- **Interprétation et limite :** Capture existante sélectionnée, pas nouvelle capture ; résolution native conservée.

## Reproduction

`python -m scripts.audit_final --stage rapport --output data/generated/10a_audit/reproduction`

Choisir un dossier neuf. Le script refuse les dossiers de collection existants. Les mêmes sources figées sont utilisées ; aucune étape d'expérience ML n'est appelée.
