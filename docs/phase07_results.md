# Phase 07 — sélection de caractéristiques et analyse de redondance

## Conclusion mesurée

La stratégie **B** est retenue selon le protocole Train : elle retire les douze duplications géométriques, conserve **60 caractéristiques** et obtient le meilleur F1 macro moyen en validation croisée. Son gain observé sur A est de **1,80 point**, avec une dispersion des plis plus faible. **Ce gain ne se confirme pas sur Validation** : le F1 macro passe de 51,05 % dans la référence historique à 49,92 %. La réduction dimensionnelle est démontrée ; une amélioration prédictive générale ne l'est pas.

La chaîne originale à 72 caractéristiques, les partitions et les artefacts de phase 06 restent inchangés. Aucun nouveau score Test n'est produit. Le modèle expérimental B reste local ; il ne remplace pas celui de phase 06.

## Protocole, provenance et périmètre autorisé

Le [protocole](phase07_protocol.md) a été figé dans le commit `58b32cb`, à partir de `origin/main` au commit `82da771`. Le [rapport Train](results/07_feature_selection/train_cv.json) a été conservé dans le commit `f51d033` avant le contrôle secondaire sur Validation. Les empreintes du CSV, du manifeste, des sources et des artefacts protégés y sont consignées.

Les quatre expériences utilisent les mêmes quinze plis externes de `RepeatedStratifiedKFold(5, 3, random_state=42)` sur **315 observations Train**, avec `SVC(kernel="rbf", C=100, gamma=0.01, random_state=42)` et un StandardScaler ajusté dans chaque apprentissage. D choisit K uniquement par une CV interne stratifiée à trois plis, en F1 macro. Les paramètres SVM ont historiquement été choisis avec Validation en phase 06 ; cette expérience reste conditionnelle à ce choix antérieur.

**Exception clarifiée par l'utilisateur :** B vérifie l'égalité exacte sur les **630 lignes Train + Validation**, et non les 944 lignes. La géométrie est aussi vérifiée indépendamment sur une image synthétique. Les lignes Test sont ignorées avant conversion des caractéristiques en nombres : aucun tableau numérique Test, aucune corrélation ou information mutuelle Test, aucun ajustement ni aucune prédiction Test. L'empreinte globale du CSV et les métadonnées nécessaires à l'audit sont vérifiées ; cela ne constitue pas une nouvelle évaluation.

## Comparaison des quatre stratégies sur Train

Les valeurs sont les moyennes ± écarts-types d'échantillon (`ddof=1`) des quinze plis externes. Le [tableau comparatif CSV](results/07_feature_selection/comparison.csv) et les [mesures par pli](results/07_feature_selection/outer_fold_metrics.csv) conservent les valeurs complètes.

- **A — 72 caractéristiques :** F1 macro **51,22 ± 5,65 %** ; exactitude 52,38 ± 5,47 % ; exactitude équilibrée 52,13 ± 5,48 %.
- **B — 60 caractéristiques :** F1 macro **53,02 ± 3,72 %** ; exactitude 54,18 ± 3,88 % ; exactitude équilibrée 53,93 ± 3,86 %.
- **C — 13 à 18 caractéristiques :** F1 macro **49,78 ± 5,16 %** ; exactitude 51,01 ± 4,83 % ; exactitude équilibrée 50,82 ± 4,86 %.
- **D — 20 à 60 caractéristiques :** F1 macro **52,20 ± 6,81 %** ; exactitude 53,86 ± 6,13 % ; exactitude équilibrée 53,54 ± 6,08 %.

![Comparaison des stratégies sur les mêmes plis Train](screenshots/07_feature_selection/comparaison_quatre_experiences.png)

C conserve, dans l'ordre des plis, **18, 13, 15, 15, 17, 17, 14, 15, 15, 18, 14, 16, 17, 16, 17** variables. La réduction est forte mais son F1 macro est inférieur à A de 1,44 point. Les composantes connexes peuvent réunir des chaînes de corrélations : toutes les paires d'un groupe ne dépassent pas nécessairement le seuil. Le représentant de variance brute maximale n'est pas nécessairement le plus utile pour la cible.

D choisit K=20 dans 2 plis, 30 dans 2 plis, 40 dans 5 plis, 50 dans 4 plis et 60 dans 2 plis ; K=10 n'est jamais retenu. Le nombre moyen est 41,33. Les décisions varient avec les données d'apprentissage et la dispersion de son F1 macro est la plus élevée des quatre stratégies. Aucun K n'est choisi d'après le pli externe réservé.

Les quinze plis répétés ne sont pas indépendants. Les écarts-types ne sont ni des intervalles de confiance ni une preuve de significativité. Le choix du meilleur des quatre résultats CV introduit aussi un optimisme de sélection. Les courbes ne permettent pas d'attribuer causalement la performance au seul nombre de variables, puisque les sous-ensembles et les plis diffèrent.

![Dimension et F1 macro par pli](screenshots/07_feature_selection/dimension_et_f1_macro.png)

## Trois notions à distinguer

### 1. Redondance structurelle exacte

À 45°, d=1 et d=2 utilisent tous deux `(1,1)` ; à 135°, tous deux utilisent `(1,-1)`. Les six descripteurs sont donc dupliqués dans ces configurations. B garde d=1 et retire les colonnes suivantes, après égalité stricte sur les 630 lignes autorisées :

- `asm_d2_a45`
- `contrast_d2_a45`
- `correlation_d2_a45`
- `variance_d2_a45`
- `idm_d2_a45`
- `entropy_d2_a45`
- `asm_d2_a135`
- `contrast_d2_a135`
- `correlation_d2_a135`
- `variance_d2_a135`
- `idm_d2_a135`
- `entropy_d2_a135`

Ce constat ne signifie pas que les 60 colonnes restantes soient indépendantes. L'extraction originale conserve toujours les 72 valeurs : seule l'entrée du pipeline expérimental est filtrée.

### 2. Corrélation statistique

À titre descriptif, C forme **17 composantes sur Train complet**. Les douze ASM forment un groupe représenté par `asm_d1_a90`, les douze variances un groupe représenté par `variance_d3_a90`, et les douze entropies un groupe représenté par `entropy_d3_a90`. Les groupes et représentants diffèrent parfois dans les plis : les listes exhaustives et variances sont dans le JSON.

Les corrélations sont calculées avant standardisation, uniquement sur l'apprentissage concerné. Le choix par variance brute dépend des unités. Une forte corrélation globale ne garantit pas l'équivalence conditionnelle aux classes ; supprimer des directions peut perdre une information prédictive utile. La heatmap ci-dessous est descriptive sur Train complet et n'a pas servi à sélectionner les plis.

![Corrélations sur Train uniquement](screenshots/07_feature_selection/correlations_train.png)

### 3. Association avec les classes et utilité prédictive

L'information mutuelle (Mutual Information, MI) est une association univariée estimée en nats, pas une importance du SVM. Les moyennes des quinze apprentissages externes D les plus élevées sont :

- `correlation_d1_a90` : 0.4212 nats ; sélection D 15/15.
- `idm_d3_a90` : 0.4050 nats ; sélection D 15/15.
- `idm_d3_a135` : 0.3914 nats ; sélection D 15/15.
- `entropy_d1_a135` : 0.3731 nats ; sélection D 15/15.
- `entropy_d2_a135` : 0.3731 nats ; sélection D 15/15.
- `asm_d2_a0` : 0.3724 nats ; sélection D 15/15.
- `correlation_d3_a90` : 0.3678 nats ; sélection D 15/15.
- `idm_d2_a90` : 0.3660 nats ; sélection D 15/15.
- `asm_d3_a90` : 0.3488 nats ; sélection D 15/15.
- `correlation_d2_a90` : 0.3449 nats ; sélection D 14/15.

Les cinq scores moyens les plus faibles sont :

- `contrast_d1_a0` : 0.0641 nats.
- `contrast_d3_a0` : 0.0969 nats.
- `contrast_d2_a0` : 0.1188 nats.
- `contrast_d3_a135` : 0.1229 nats.
- `contrast_d1_a45` : 0.1314 nats.

Ces valeurs ne prouvent pas l'absence d'utilité dans une combinaison multivariée. Neuf colonnes de contraste ne sont jamais retenues par D, mais aucune suppression automatique supplémentaire n'est appliquée. Le [CSV d'analyse des 72 variables](results/07_feature_selection/feature_analysis.csv) conserve scores moyens, écarts-types et fréquences A/B/C/D.

![Classement MI descriptif](screenshots/07_feature_selection/classement_information_mutuelle.png)

Treize variables sont sélectionnées par D dans les quinze plis : `correlation_d1_a90`, `entropy_d1_a135`, `asm_d2_a0`, `entropy_d2_a0`, `idm_d2_a90`, `entropy_d2_a135`, `asm_d3_a45`, `asm_d3_a90`, `correlation_d3_a90`, `idm_d3_a90`, `entropy_d3_a90`, `asm_d3_a135`, `idm_d3_a135`.

En particulier, `entropy_d1_a135` **et** `entropy_d2_a135`, pourtant identiques, sont toutes deux sélectionnées dans 15/15 plis. La sélection univariée MI ne supprime donc pas nécessairement la redondance exacte. B retire systématiquement les doublons prescrits ; C choisit un représentant par composante statistique ; D choisit selon l'association avec les classes. Ce sont trois critères différents.

![Fréquences de sélection de toutes les variables](screenshots/07_feature_selection/frequences_selection.png)

## Contrôle secondaire sur Validation

Après la décision Train, B est ajusté sur les **315 Train**, sans réajustement Train + Validation, puis prédit une fois les **315 Validation**. Le [rapport Validation distinct](results/07_feature_selection/validation.json) conserve les cinq métriques, le rapport par classe, la matrice de confusion, les 60 noms retenus et l'empreinte du modèle local.

- **Exactitude :** phase 07 B 50,48 %, référence historique A 51,43 %, différence -0,95 points,
- **Précision macro :** phase 07 B 51,49 %, référence historique A 52,86 %, différence -1,37 points,
- **Rappel macro :** phase 07 B 50,18 %, référence historique A 51,12 %, différence -0,94 points,
- **F1 macro :** phase 07 B 49,92 %, référence historique A 51,05 %, différence -1,13 points,
- **Exactitude équilibrée :** phase 07 B 50,18 %, référence historique A 51,12 %, différence -0,94 points,

Cela représente **159/315 prédictions correctes**, contre 162/315 historiquement. Validation avait déjà servi à sélectionner les modèles et paramètres en phase 06 ; elle est réutilisée pour un contrôle de développement, **pas comme test indépendant**. Son résultat inférieur est conservé sans nouvelle recherche. Aucun résultat ne permet d'annoncer un gain sur Test, dont l'évaluation historique reste consommée.

## Reproduction, figures et tests

Les commandes de l'expérience déjà exécutée, dans cet ordre, sont :

```powershell
& .\.venv\Scripts\python.exe -m scripts.experiment_feature_selection --stage cv
& .\.venv\Scripts\python.exe -m scripts.experiment_feature_selection --stage validation
$env:MPLBACKEND = "Agg"
& .\.venv\Scripts\python.exe -m scripts.experiment_feature_selection --stage figures
```

Ces étapes refusent les sorties existantes. Pour reproduire seulement les figures dans un nouveau répertoire ignoré, sans réentraîner ni réévaluer Validation :

```powershell
& .\.venv\Scripts\python.exe -m scripts.plot_feature_selection --output data/generated/07_feature_selection/figures_reproduites
```

Le CSV d'analyse existant est réutilisé seulement s'il correspond au rapport figé ; aucun fichier existant n'est remplacé. Les cinq PNG sont à **300 dpi** et leur [manifeste](screenshots/07_feature_selection/manifest_figures.json) consigne dimensions, empreintes et source JSON. Les versions validées sont celles du projet ; aucun paquet n'a été installé. Le calcul interne est limité à un thread pour éviter la surallocation sur les petits tableaux.

La suite actuelle compte **199 tests réussis et un cas désélectionné**, avec un avertissement externe anyio. L'exclusion exacte, autorisée par l'utilisateur, évite de lire les deux images Test du test d'intégration existant :

```powershell
& .\.venv\Scripts\python.exe -m pytest -q --deselect 'tests/test_feature_extraction.py::test_two_real_images_per_partition_are_finite_reproducible_and_unchanged[test]'
```

Aucun test existant n'est modifié. Les vingt nouveaux cas couvrent les doublons exacts, les composantes connexes, les départages déterministes, les pipelines, les rôles des partitions, la CV imbriquée, l'absence de conversion des valeurs Test, la préservation des entrées et le rendu reproductible sans `fit` ou `predict`.

## Limites et décision

- **Retenir B comme variante expérimentale compacte** : 60 variables, meilleur F1 CV observé, mais pas de confirmation du gain sur Validation. Ne pas remplacer silencieusement la référence de phase 06.
- Ne pas assimiler les groupes corrélés à des variables inutiles : C dégrade ici le F1 moyen malgré sa forte réduction.
- D révèle des associations utiles, mais conserve parfois deux copies d'une même information et n'est pas le gagnant du protocole.
- Le noyau RBF conserve le même `gamma=0.01` : retirer des dimensions change les distances et donc la géométrie effective du noyau. Cette comparaison à paramètres fixes n'est pas une recherche de l'optimum de chaque représentation.
- Les observations sont peu nombreuses ; les quasi-doublons et sources physiques communes ne sont pas exclus par l'audit SHA-256. Les limites des descripteurs globaux, de l'échelle et de l'orientation restent applicables.

La phase s'arrête à cette analyse. Aucune nouvelle évaluation Test, aucun développement Streamlit et aucune phase 08 ne sont engagés.
