# Phase 09 — GLCM Texture Analyzer

## Périmètre livré

Application Streamlit en français pour expliquer les calculs existants et consulter les résultats figés. Cette phase n'introduit aucun entraînement, aucune expérience ML et aucune nouvelle évaluation Test. Les phases 06, 07 et 08 restent les références scientifiques. Voir l'[audit préalable](phase09_streamlit_audit.md).

## Architecture

`app.py` définit la navigation par `st.Page` / `st.navigation`, l'import commun en session et le chargement du thème. L'interface est séparée du package scientifique historique :

```text
app.py
.streamlit/config.toml             # thème natif, limites et serveur local
streamlit_app/
  config.py                       # chemins relatifs, rapports et modèles autorisés
  ui.py                           # présentation, messages et image de session
  charts.py                       # graphiques scientifiques Matplotlib
  services/
    data_service.py               # manifestes, JSON figés et aperçus Train
    image_service.py              # import validé et appels au package existant
    prediction_service.py         # authentification et inférence seule
  views/                          # huit vues indépendantes
  styles/theme.css                # compléments limités au thème natif
scripts/capture_streamlit.js       # parcours Playwright des captures réelles
tests/test_streamlit_services.py
tests/test_streamlit_ui.py
```

Cette séparation permet de vérifier les services sans navigateur. Les vues utilisent les mêmes résultats ; aucune formule scientifique n'est dupliquée dans l'interface.

## Les huit pages

1. **Tableau de bord** : 944 images, 8 classes, 72 caractéristiques, 16 niveaux et 6 descripteurs ; pipeline et référence Test historique séparée de Validation.
2. **Dataset** : distributions depuis le manifeste, trois aperçus Train maximum, métadonnées Train / Validation. Les effectifs Test sont des métadonnées ; aucune image Test n'est affichée.
3. **Prétraitement** : RGB, niveaux de gris, quantification et histogrammes. Images importées traitées en mémoire, sans redimensionnement pour les calculs.
4. **Matrices GLCM** : distance, angle, comptages orientés, symétrisation, normalisation, heatmap, tableau complet 16 × 16 et comparaison des directions.
5. **Caractéristiques** : six formules et interprétations, valeurs par configuration, tableau ordonné des 72 entrées et téléchargement des valeurs de l'image importée uniquement.
6. **Classification** : prédiction explicite avec les vrais SVM historiques à huit ou quatre classes, si les artefacts locaux sont présents et compatibles.
7. **Résultats historiques** : JSON figés des phases 06–08, métriques, matrices de confusion et limites. Aucun appel de prédiction dans cette page.
8. **Méthodologie et limites** : contexte universitaire, technologies, références et distinction entre limites théoriques et effets mesurés.

## Fonctions scientifiques réutilisées

- `load_image` : lecture OpenCV historique pour les aperçus Train.
- `to_grayscale` : `cv2.cvtColor`, ordre BGR explicite ; RGB réservé à l'affichage.
- `quantize_grayscale` : `gray // 16`, valeurs entières 0–15.
- `compute_glcm` : 16 niveaux, distances 1/2/3, angles 0/45/90/135°, résultat `(16,16,3,4)`.
- `extract_glcm_features` : ASM, contraste, corrélation, variance marginale des lignes, IDM et entropie en bits.
- `FEATURE_COLUMNS` : ordre historique inchangé, distance → orientation → descripteur ; aplatissement C de `(3,4,6)` vers `(72,)`.

Les comptages symétriques valent `C + C.T`, diagonale comprise, puis chaque matrice est normalisée par sa propre somme. Les déplacements diagonaux arrondis identiques pour d=1 et d=2 sont signalés ; aucune colonne n'est supprimée du pipeline à 72 entrées. La corrélation vaut zéro pour une marge constante. ASM n'est pas Energy.

## Installation et lancement

Environnement vérifié : Python 3.12.1, Streamlit 1.57.0, Pandas 3.1.1 et les versions scientifiques déjà utilisées par le projet. `requirements-app.txt` inclut les dépendances scientifiques de `requirements.txt` ; `requirements-dev.txt` ajoute pytest. Aucun paquet n'a été installé pendant cette phase, les bibliothèques étant déjà disponibles.

Depuis un clone du dépôt :

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
& .\.venv\Scripts\python.exe -m streamlit run app.py
```

Ouvrir [l'application locale](http://127.0.0.1:8501). Le serveur écoute volontairement sur la boucle locale. Cette livraison publie le code dans GitHub, pas un hébergement Internet de l'application. Pour une démonstration en réseau, adapter explicitement l'adresse et les protections de l'hébergement.

Le clone contient les manifestes et rapports, pas DTD, le CSV de caractéristiques ni les pickles. Sans images locales, seuls les aperçus Train sont indisponibles ; l'exemple synthétique, les transformations et les résultats archivés fonctionnent. Le CSV de caractéristiques local n'est jamais chargé par l'application.

## Inférence et provenance

Les modèles locaux attendus sont :

- `data/models/06_classification/selected_pipeline.pkl` : SVM huit classes, scaler ajusté sur les 315 Train.
- `data/models/08_four_class/selected_pipeline.pkl` : SVM quatre classes, scaler ajusté sur les 160 Train retenus.

Chaque pipeline est vérifié par SHA-256 contre son rapport historique, version scikit-learn, types des étapes, 72 entrées, effectif du scaler, classes et paramètres RBF `C=100`, `gamma=0.01`. Le modèle quatre classes est aussi relié aux rapports de sélection et de comparaison par leurs empreintes. Aucun pickle importé par l'utilisateur n'est accepté. Ces contrôles supposent un dépôt et des rapports de confiance : une empreinte n'est pas une signature indépendante de l'éditeur.

La forêt aléatoire ne dispose pas d'artefact sauvegardé : ses résultats archivés restent visibles, son inférence est indisponible. Aucun remplacement n'est entraîné. Pour retrouver l'inférence sur une autre machine, restaurer seulement les artefacts historiques de confiance aux chemins attendus avec la même version de scikit-learn, sans les régénérer.

`predict` est déclenché uniquement par le bouton. Les scores OVR affichés sont des scores de décision multiclasses non calibrés, pas des probabilités. La classe provient de `predict`, pas d'un argmax reconstruit. Une image importée ne produit aucune nouvelle mesure d'accuracy. La texture synthétique déterministe fournie pour la démonstration n'a pas de label réel.

## Protection, cache et limites

- Extensions et contenu JPEG/PNG contrôlés ; 8 Mio maximum, 4 millions de pixels maximum, largeur et hauteur d'au moins 4 pixels.
- Vérification des en-têtes avant décodage, gestion des fichiers corrompus et des images démesurées.
- L'empreinte d'un import identique à une image Test du manifeste est bloquée **avant décodage**. Ce garde ne reconnaît pas une image Test réencodée ou retouchée : l'utilisateur doit respecter le protocole et ne pas en importer.
- Les aperçus acceptent uniquement un chemin Train inscrit au manifeste, résolu dans le répertoire prévu, avec vérification de l'empreinte.
- `st.cache_data` borné pour rapports, manifeste, images et calculs ; `st.cache_resource` borné pour les pipelines authentifiés. Les octets importés et la prédiction courante restent en session.
- Aucune écriture d'image, de CSV source, de rapport historique ou de modèle par l'application. Seul un téléchargement explicite des caractéristiques de l'import est proposé au navigateur.
- Les données locales ignorées restent exclues de Git. Les captures contiennent quelques aperçus Train, pas une redistribution du dataset.
- Quelques libellés techniques natifs du navigateur ou de Streamlit peuvent rester en anglais (outil d'un tableau, sélecteur système). Tous les contenus éditoriaux de l'application sont en français.

## Résultats présentés et limites scientifiques

La référence à huit classes reste **53,50 % d'exactitude et 52,91 % de F1 macro sur Test**, mesures historiques uniques. La forêt ne possède pas de résultat Test publié. La stratégie B de phase 07 atteint un meilleur F1 moyen Train CV, mais son F1 Validation de 49,92 % n'améliore pas la référence de 51,05 %.

L'expérience quatre classes conserve `knitted`, `cracked`, `striped`, `fibrous` et 160 Train / 160 Validation. SVM Train CV : exactitude 66,88 %, F1 macro 66,74 % ; forêt : 59,38 % et 59,17 %. Validation SVM : exactitude 62,50 %, précision macro 64,61 %, rappel macro 62,50 %, F1 macro 62,86 %, exactitude équilibrée 62,50 %, soit 100/160 prédictions correctes. Le seuil >70 % n'est pas atteint. Cette tâche restreinte n'est pas directement comparable au Test huit classes ; Validation reste un contrôle secondaire de développement réutilisé.

La perte d'information couleur, la quantification, l'échelle et l'orientation sont des limites possibles. Aucune ablation ne mesure leur contribution aux erreurs. Aucune causalité quantitative n'est ajoutée à l'interface.

## Tests et vérification navigateur

```powershell
& .\.venv\Scripts\python.exe -m pytest -q --deselect 'tests/test_feature_extraction.py::test_two_real_images_per_partition_are_finite_reproducible_and_unchanged[test]'
```

Le cas exclu reste intact : il ouvrirait deux images réelles Test. Les autres tests historiques sont conservés. Les nouveaux tests couvrent imports, BGR/RGB, limites, blocage Test avant décodage, calculs et ordre des colonnes, fichiers absents, rejet d'un modèle altéré avant désérialisation, inférence reproductible sans `fit`, graphiques et les huit vues via `AppTest`. Une copie sans modèles signale les tests d'inférence locale comme ignorés, sans produire de faux artefact.

**Vérification locale : 244 tests réussis, 1 cas désélectionné**, dont 29 nouveaux tests. Un garde Python d'audit a bloqué tout accès potentiel aux chemins des images Test : **zéro tentative détectée**. Un premier lanceur local a échoué à la collecte faute de racine dans `sys.path` ; sa correction n'a changé aucun test. Le seul avertissement restant vient du plugin externe AnyIO (`CallSpec2`, dépréciation pour pytest 10).

Les empreintes de 70 fichiers de référence ont été comparées avant/après ; seule la mise à jour autorisée de l'inventaire documentaire `docs/screenshots/README.md` diffère. Les charges utiles scientifiques historiques restent identiques. Les tailles et dates de modification de 5 673 fichiers bruts sont inchangées ; ce contrôle ne relit pas les images Test. Le [compte rendu vérifiable](results/09_streamlit/verification.json) conserve les contrôles réalisés.

Le parcours Playwright vérifie la navigation, un import valide, un fichier invalide, les contrôles GLCM, les deux modèles sur une texture synthétique sans label et les vues historiques. Les captures sont contrôlées visuellement. Le contrôle tablette 1024 × 1366 ne détecte pas de débordement horizontal du document.

Les [vingt captures réelles et leur procédure de régénération](screenshots/09_streamlit/README.md) proviennent de l'application exécutée. Les vues longues sont capturées avec une fenêtre plus haute ; les vues de détail 13 et 19 utilisent un défilement réel. Aucun résultat n'est recomposé dans une image simulée.

## Références officielles

- [Streamlit : navigation](https://docs.streamlit.io/develop/api-reference/navigation/st.navigation), [import de fichiers](https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader), [AppTest](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.AppTest).
- [scikit-image : graycomatrix](https://scikit-image.org/docs/stable/api/skimage.feature.html#skimage.feature.graycomatrix).
- [OpenCV : conversions de couleur](https://docs.opencv.org/4.x/de/d25/imgproc_color_conversions.html).
- [scikit-learn : persistance des modèles](https://scikit-learn.org/stable/model_persistence.html).

L'API Streamlit effectivement utilisée est celle de la version locale 1.57.0 ; la documentation publiée peut décrire une version plus récente.
