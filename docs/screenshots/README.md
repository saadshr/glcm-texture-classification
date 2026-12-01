# Figures scientifiques du projet

Les PNG sont exportés à 300 dpi pour le rapport universitaire et les diapositives. Les métadonnées, dimensions, empreintes et sources sont conservées dans [manifest_figures.json](manifest_figures.json). Les noms et légendes distinguent les calculs rétrospectifs des résultats mesurés pendant la phase 06. La résolution d'export ne crée aucun détail supplémentaire dans l'image synthétique 4×4.

## Inventaire par phase

- **01–02 :** aucune capture historique des opérations Git ou de rédaction n'a été conservée. Aucune capture artificielle de terminal ou de code n'est ajoutée ; ces étapes ne nécessitent pas de figure scientifique supplémentaire.
- **03 — préparation du dataset :** [audit reconstitué](03_preparation_dataset/audit_doublons_reconstitue.png) à partir du rapport JSON existant : 960 chemins, 944 contenus, 16 paires dont 8 inter-partitions officielles. Il s'agit d'une illustration rétrospective.
- **04 — prétraitement et GLCM :** [image synthétique, gris, quantification et heatmap](04_pretraitement_glcm/pretraitement_synthetique_regenere.png), puis [comptage orienté, symétrique et normalisé](04_pretraitement_glcm/comparaison_symetrie_glcm.png). Ces figures sont régénérées avec le programme existant et ne contiennent pas d'image DTD brute.
- **05 — caractéristiques :** [tableau des six descripteurs](05_caracteristiques/descripteurs_exemples_synthetiques.png) recalculés sur les exemples uniformes, diagonaux et synthétiques du projet. Ces valeurs illustrent les formules et ne représentent pas des performances de classification.
- **06 — classification :** [distribution des classes](06_classification/distribution_des_classes.png), [comparaison sur Validation](06_classification/comparaison_modeles_validation.png), [confusion SVM sur Validation](06_classification/matrice_confusion_validation_svm.png), [confusion forêt sur Validation](06_classification/matrice_confusion_validation_foret_aleatoire.png), [confusion finale sur Test](06_classification/matrice_confusion_test_final.png), [métriques](06_classification/tableau_des_metriques.png) et [rapport par classe final](06_classification/rapport_par_classe_test_final.png).

## Régénération sans réentraînement

Depuis la racine du dépôt, avec les dépendances installées :

```powershell
$env:MPLBACKEND = "Agg"
& .\.venv\Scripts\python.exe -m scripts.generate_figures --output-root data/generated/figures_reproduites
```

Le répertoire de sortie doit être neuf : aucun PNG existant n'est écrasé. Le script lit les rapports figés et recalcule seulement les petits exemples synthétiques. Il n'ajuste aucun modèle et ne prédit pas de nouveau sur Test. Les trois matrices de confusion utilisent une échelle commune d'effectifs, les barres de scores partent de zéro et les nombres publiés proviennent des JSON. Les tableaux affichent des pourcentages arrondis ; les JSON gardent les valeurs mesurées complètes.

Le script source est [scripts/generate_figures.py](../../scripts/generate_figures.py) et les fonctions de rendu sont dans [glcm_texture/reporting.py](../../glcm_texture/reporting.py). Les images DTD, le CSV de caractéristiques et les modèles restent locaux et ignorés par Git. Aucune figure d'interface Streamlit n'existe : cette interface n'est pas développée pendant cette phase.

## Phase 07 — sélection de caractéristiques

Cinq PNG supplémentaires à 300 dpi : [comparaison des stratégies](07_feature_selection/comparaison_quatre_experiences.png), [corrélations Train](07_feature_selection/correlations_train.png), [classement MI](07_feature_selection/classement_information_mutuelle.png), [fréquences de sélection](07_feature_selection/frequences_selection.png) et [dimension contre F1 macro](07_feature_selection/dimension_et_f1_macro.png). Leur [manifeste distinct](07_feature_selection/manifest_figures.json) conserve la source JSON et les empreintes. Les figures des phases précédentes restent inchangées.

Les cinq figures utilisent seulement les rapports Train figés ; elles ne refont aucune prédiction. Les barres d’erreur sont des écarts-types sur des plis répétés qui se chevauchent. La corrélation Train complète est descriptive ; chaque sélection C est ajustée séparément dans son pli.

```powershell
& .\.venv\Scripts\python.exe -m scripts.plot_feature_selection --output data/generated/07_feature_selection/figures_reproduites
```

Choisir un dossier neuf. Le CSV d’analyse existant est vérifié puis réutilisé, sans écrasement. Les résultats et limites sont détaillés dans le [rapport de phase 07](../phase07_results.md). Aucun accès prédictif à Test, aucune figure Streamlit et aucune phase 08 ne sont ajoutés.
