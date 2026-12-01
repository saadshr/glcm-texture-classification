# Phase 09 — audit avant développement de l'application

## État initial et périmètre

Base vérifiée : `main` et `origin/main` sur `a8c7ed57938d0f03914278685d5796c1865aa736`, dépôt propre après `git fetch origin`. Phases 06, 07 et 08 présentes. Développement sur `feat/phase09-streamlit-dashboard` uniquement. Les empreintes des sources historiques, rapports, figures, manifestes, CSV et modèles sont conservées localement pour le contrôle final ; les fichiers bruts sont suivis par taille/date sans ouvrir les images Test.

Les répertoires existants séparent les fonctions `glcm_texture/`, les scripts d'expérience, les tests, les métadonnées et les rapports scientifiques. Les données brutes, le CSV de caractéristiques et les trois modèles locaux sont ignorés par Git. Aucun téléchargement, installation, réentraînement ou nouvelle évaluation du Test n'est nécessaire pour cette application.

## Fonctions réutilisées

- `load_image` : lecture OpenCV BGR `uint8`, sans rotation EXIF et sans modification du fichier, utilisée pour les aperçus Train contrôlés.
- `to_grayscale` : `cv2.cvtColor` avec ordre BGR/RGB explicite ; la relation pondérée 0,299R + 0,587G + 0,114B est une approximation des arrondis entiers OpenCV.
- `quantize_grayscale` : division entière `gray // 16`, indépendante du contenu, niveaux 0 à 15.
- `compute_glcm` : distances 1/2/3 et angles 0/45/90/135°, taille `(16,16,3,4)`. Comptage orienté, symétrisation `C + C.T`, puis normalisation individuelle de chaque matrice.
- `extract_glcm_features` : les six fonctions NumPy existantes, tableau `(3,4,6)` ; aplatissement C en 72 valeurs dans l'ordre exact de `FEATURE_COLUMNS`.
- Les fonctions d'entraînement et d'évaluation des scripts restent disponibles pour la reproductibilité historique, mais **ne sont pas appelées par l'application**. Les pages d'évaluation lisent exclusivement les JSON et CSV de résultats.

Un adaptateur mémoire est nécessaire pour les fichiers importés : mêmes flags `imdecode` que `load_image`, vérification du format et des dimensions avant décodage, puis réutilisation des fonctions métier. Aucun fichier temporaire de l'image utilisateur n'est écrit. Aucun autre calcul GLCM/Haralick n'est réimplémenté.

## Conventions importantes

Les lignes croissent vers le bas. Les décalages diagonaux de distances nominales 1 et 2 coïncident après arrondi : `(1,1)` à 45° et `(1,-1)` à 135°. L'interface l'explique sans corriger ou modifier la représentation originale. La symétrie double aussi la diagonale. Chaque GLCM normalisée somme à 1, pas l'ensemble des douze. L'ASM n'est pas l'énergie ; l'entropie est en bits et la corrélation de marge constante vaut 0 selon la convention du projet. La variance est marginale selon les lignes.

## Artefacts réellement disponibles

- **SVM huit classes :** `data/models/06_classification/selected_pipeline.pkl`, empreinte conforme à `validation.json`. Pipeline StandardScaler + SVC RBF, 72 entrées, scaler ajusté sur 315 Train, `C=100`, `gamma=0.01`, huit classes. `probability=False`, décision multiclasses OVR.
- **Forêt huit classes :** rapports Validation et matrices présents ; **aucun modèle ajusté sauvegardé**. Pas d'inférence Random Forest et aucun entraînement de remplacement.
- **SVM quatre classes :** `data/models/08_four_class/selected_pipeline.pkl`, empreinte conforme au rapport Validation. StandardScaler + SVC, 72 entrées, scaler ajusté sur 160 Train ; `knitted`, `cracked`, `striped`, `fibrous`, `C=100`, `gamma=0.01`. Même absence de probabilités calibrées.
- **Phase 07 :** pipeline B local à 60 entrées et rapports A/B/C/D présents ; présenté comme expérience de sélection, pas substitué au SVM de référence à 72 entrées.

Les pipelines incluent déjà leurs scalers : ne jamais standardiser deux fois ni ajuster un nouveau scaler. Les scores OVR ne sont pas des probabilités, ne sont pas comparables entre protocoles et ne constituent pas une confiance calibrée. L'étiquette est obtenue par `predict`, indépendamment d'un éventuel classement graphique des scores.

## Données et protection du Test

Le manifeste expérimental contient 944 références uniques : 315 Train, 315 Validation et 314 Test, huit classes. `dotted` a 35/35/34 observations ; les autres 40/40/40. Le CSV local à 76 colonnes n'est **jamais lu par l'application**. Les métadonnées Test servent seulement aux distributions agrégées et à une liste de SHA-256 empêchant l'analyse d'un fichier importé identique au Test. Aucun aperçu ou sélecteur d'image Test n'est proposé.

Les aperçus sont exclusivement Train et limités à quelques images par classe, avec vérification de chemin et d'empreinte. Le laboratoire utilise par défaut une texture synthétique déterministe, identifiée comme telle et sans vérité terrain. Ses prédictions sont qualitatives et ne produisent aucune accuracy.

## Environnement et architecture retenue

Python 3.12, Streamlit **1.57.0** et pandas **3.1.1** déjà disponibles, avec les dépendances scientifiques épinglées du projet. Aucun paquet installé. Playwright est disponible via l'outil navigateur ; son paquet Python n'est pas installé et ne sera pas ajouté pour satisfaire artificiellement la consigne. Matplotlib suffit aux figures ; Plotly n'est pas nécessaire.

Huit vues, trois services (données, images/calculs, inférence), composants communs et thème natif Streamlit avec CSS ciblé. Les chemins sont relatifs à la racine découverte par `__file__`. Les caches sont bornés ; modèles chargés seulement depuis les chemins fixes locaux après contrôle SHA-256, version et compatibilité. Un clone sans modèles ou images locaux conserve les rapports et la démonstration synthétique ; les fonctions manquantes affichent un état indisponible explicite.

Références : [documentation Streamlit](https://docs.streamlit.io/develop/api-reference), documentation embarquée dans la version 1.57.0 installée, [graycomatrix](https://scikit-image.org/docs/0.26.x/api/skimage.feature.html#skimage.feature.graycomatrix), [SVC](https://scikit-learn.org/1.8/modules/generated/sklearn.svm.SVC.html).
