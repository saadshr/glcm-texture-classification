# Collection de soutenance — illustrations vérifiées

Sélection préparatoire, sans rédaction du rapport ni création de PowerPoint. Les emplacements sont indicatifs, à adapter au modèle ENSAM officiel qui n'a pas encore été fourni.

Les copies historiques restent identiques octet par octet. Les nouveaux exemples sont synthétiques et déterministes. Aucune image Test n'est ouverte. Aucun score ML n'est recalculé. Les figures nouvelles du rapport sont exportées à 300 dpi ; celles de présentation à 2560 × 1440 pixels (160 dpi). La capture conserve sa résolution native, sans lui attribuer artificiellement 300 dpi.

## Inventaire commenté

### 01_chaine_traitement.png

![Six étapes du pipeline](01_chaine_traitement.png)

- **Description et objectif :** Six étapes du pipeline.
- **Emplacement conseillé :** Diapositive 2.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py), [app.py](../../../app.py), [glcm_texture/classification.py](../../../glcm_texture/classification.py), [data/metadata/dtd_split1_clean_manifest.csv](../../../data/metadata/dtd_split1_clean_manifest.csv).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Schéma explicatif, sans nouveau résultat.

### 02_donnees_et_partitions.png

![944 contenus et trois partitions](02_donnees_et_partitions.png)

- **Description et objectif :** 944 contenus et trois partitions.
- **Emplacement conseillé :** Diapositive 3.
- **Source :** [data/metadata/dtd_split1_clean_manifest.csv](../../../data/metadata/dtd_split1_clean_manifest.csv).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** SHA-256 ne prouve pas l'absence de quasi-doublons.

### 03_comparaison_pretraitement.png

![RGB, gris et quantification côte à côte](03_comparaison_pretraitement.png)

- **Description et objectif :** RGB, gris et quantification côte à côte.
- **Emplacement conseillé :** Diapositive 4.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Image synthétique, aucune photo Test.

### 04_comprendre_cooccurrence.png

![Quatre étapes de construction de la GLCM](04_comprendre_cooccurrence.png)

- **Description et objectif :** Quatre étapes de construction de la GLCM.
- **Emplacement conseillé :** Diapositive 5.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Zoom du support 0–3 dans les matrices calculées 16×16.

### 05_descripteurs_et_vecteur.png

![Six descripteurs et signature de 72 valeurs](05_descripteurs_et_vecteur.png)

- **Description et objectif :** Six descripteurs et signature de 72 valeurs.
- **Emplacement conseillé :** Diapositive 6.
- **Source :** [glcm_texture/preprocessing.py](../../../glcm_texture/preprocessing.py), [glcm_texture/glcm.py](../../../glcm_texture/glcm.py), [glcm_texture/features.py](../../../glcm_texture/features.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Noms et dimensions du pipeline conservés.

### 06_resultats_huit_classes.png

![Comparaison Validation et rappel distinct du Test SVM](06_resultats_huit_classes.png)

- **Description et objectif :** Comparaison Validation et rappel distinct du Test SVM.
- **Emplacement conseillé :** Diapositive 7.
- **Source :** [docs/results/06_classification/validation.json](../../../docs/results/06_classification/validation.json), [docs/results/06_classification/test_final.json](../../../docs/results/06_classification/test_final.json), [glcm_texture/classification.py](../../../glcm_texture/classification.py).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Aucun Test forêt ; les deux partitions ne sont pas mélangées.

### 07_selection_caracteristiques.png

![F1 Train CV et absence de confirmation Validation](07_selection_caracteristiques.png)

- **Description et objectif :** F1 Train CV et absence de confirmation Validation.
- **Emplacement conseillé :** Diapositive 8.
- **Source :** [docs/results/07_feature_selection/train_cv.json](../../../docs/results/07_feature_selection/train_cv.json), [docs/results/07_feature_selection/validation.json](../../../docs/results/07_feature_selection/validation.json), [docs/results/06_classification/validation.json](../../../docs/results/06_classification/validation.json).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Écarts-types de plis dépendants, pas IC.

### 08_experience_quatre_classes.png

![Comparaison Train et contrôle secondaire quatre classes](08_experience_quatre_classes.png)

- **Description et objectif :** Comparaison Train et contrôle secondaire quatre classes.
- **Emplacement conseillé :** Diapositive 9.
- **Source :** [docs/results/08_four_class/train_comparison.json](../../../docs/results/08_four_class/train_comparison.json), [docs/results/08_four_class/validation.json](../../../docs/results/08_four_class/validation.json).
- **Nature :** illustration explicative nouvelle.
- **Interprétation et limite :** Le résultat ne prouve pas un gain sur la tâche à huit classes.

### 09_application_streamlit.png

![Vraie interface de démonstration](09_application_streamlit.png)

- **Description et objectif :** Vraie interface de démonstration.
- **Emplacement conseillé :** Diapositive 10.
- **Source :** [docs/screenshots/09_streamlit/01_dashboard.png](../../../docs/screenshots/09_streamlit/01_dashboard.png), [docs/screenshots/09_streamlit/manifest_captures.json](../../../docs/screenshots/09_streamlit/manifest_captures.json), [docs/results/09_streamlit/verification.json](../../../docs/results/09_streamlit/verification.json).
- **Nature :** capture réelle historique sélectionnée.
- **Interprétation et limite :** Réemploi explicite de la capture historique, pas de capture fabriquée.

## Reproduction

`python -m scripts.audit_final --stage presentation --output data/generated/10a_audit/reproduction`

Choisir un dossier neuf. Le script refuse les dossiers de collection existants. Les mêmes sources figées sont utilisées ; aucune étape d'expérience ML n'est appelée.
