# Phase 07 — protocole figé avant expérience

## Objectif et données protégées

Comparer quatre stratégies de sélection sur les 315 observations Train du CSV existant : 72 caractéristiques, huit classes, partitions inchangées 315/315/314. La chaîne d'extraction à 72 valeurs et tous les artefacts de phase 06 restent intacts. Aucun résultat Test n'est recalculé, chargé pour analyse ou utilisé pour sélectionner une stratégie.

**Clarification explicite de l'utilisateur :** l'audit d'égalité exacte de B est limité à Train + Validation (630 lignes), contrairement à la demande initiale portant sur 944 lignes. Les 314 lignes Test sont ignorées avant conversion numérique. La lecture séquentielle du CSV unique et son empreinte globale sont nécessaires à l'intégrité ; les métadonnées de partition servent seulement aux contrôles de provenance et d'effectifs. Aucun tableau numérique Test n'est créé. L'équivalence géométrique est vérifiée indépendamment sur une image synthétique et dans les paramètres de l'implémentation. La vérification empirique sur les 944 lignes n'est donc pas revendiquée.

Le test d'intégration existant `test_two_real_images_per_partition_are_finite_reproducible_and_unchanged[test]` est exclu à l'exécution, sur instruction explicite de l'utilisateur, pour ne pas lire les images Test. Aucun test existant n'est modifié. Les cas synthétiques dont le rôle s'appelle « test » restent exécutés.

## Validation croisée commune

Train exclusivement : `RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=42)`. Les quinze paires d'indices sont matérialisées une seule fois, réutilisées exactement pour A, B, C et D et conservées dans le rapport. Chaque pipeline utilise `SVC(kernel="rbf", C=100, gamma=0.01, random_state=42)`. Ces paramètres proviennent de la phase 06, qui avait déjà utilisé Validation ; les résultats restent donc une analyse de développement conditionnelle à ce choix historique.

L'ordre est **sélection → StandardScaler → SVC**. Le scaler est ajusté à l'intérieur de chaque pli d'apprentissage, jamais sur le pli réservé. Aucun réajustement Train + Validation. Aucun paramètre du SVM n'est recherché pendant cette phase.

Le calcul interne est limité à un thread BLAS/OpenMP avec `threadpoolctl`, déjà fourni avec scikit-learn, pour éviter la surallocation de threads sur ces petits tableaux. Aucun paquet n'est installé. Cette limite ne change ni les plis, ni les paramètres, ni le critère de sélection.

## Quatre expériences

- **A :** les 72 caractéristiques originales, sans sélection.
- **B :** conserver les configurations diagonales de distance 1 et retirer les six colonnes de distance 2 à 45° et les six à 135°. Les décalages entiers identiques `(1,1)` et `(1,-1)` sont vérifiés avec le code existant ; l'égalité empirique est stricte (`array_equal`, pas un seuil de corrélation) sur les 630 lignes autorisées, puis dans chaque pli Train. Toute divergence arrête l'expérience. Attendu : 60 colonnes.
- **C :** Pearson absolu `>= 0.95`, calculé uniquement dans le pli d'apprentissage. Les composantes connexes du graphe définissent les groupes, y compris les chaînes dont certaines paires extrêmes sont sous le seuil. Un représentant par groupe maximise la variance brute (`ddof=0`) du pli ; les égalités exactes sont départagées par nom lexical. L'ordre de sortie reste celui de `FEATURE_COLUMNS`. Les colonnes constantes sont des composantes isolées. Le choix par variance brute dépend des unités et peut favoriser certains descripteurs ; il est imposé par le protocole et n'est pas une importance prédictive.
- **D :** `SelectKBest` avec `mutual_info_classif(random_state=42, discrete_features=False, n_neighbors=3, copy=True, n_jobs=1)`. K parmi 10, 20, 30, 40, 50, 60. Dans chaque pli externe, `StratifiedKFold(n_splits=3, shuffle=True, random_state=42)` recherche K uniquement dans l'apprentissage externe, avec score F1 macro. Le pipeline complet est réajusté dans chaque pli interne. `GridSearchCV(refit=True)` réajuste le meilleur pipeline sur l'apprentissage externe, puis une seule prédiction est faite sur le pli externe réservé. Une égalité des scores internes retient le premier K de la liste croissante. Les égalités de scores MI suivent la version épinglée de SelectKBest ; aucun départage supplémentaire n'est inventé.

## Mesures et choix avant Validation

Pour chaque stratégie : moyenne et écart-type d'échantillon (`ddof=1`) sur les quinze plis de F1 macro, Accuracy et Balanced Accuracy. Les nombres de variables sont conservés pli par pli, avec noms, groupes C, scores MI et K de D. Les fréquences comptent les quinze ajustements externes (pas les plis internes). Le classement MI descriptif utilise la moyenne des scores des quinze ajustements externes D ; il ne mesure ni causalité ni importance du SVM et peut partager le signal entre variables redondantes.

Le choix maximise la moyenne F1 macro, puis minimise son écart-type, puis le nombre moyen de variables, puis l'identifiant A/B/C/D. Cette règle est fixée avant les mesures. Les plis répétés se chevauchent : l'écart-type décrit leur dispersion, pas un intervalle de confiance ou quinze expériences indépendantes. Choisir le meilleur résultat parmi quatre stratégies introduit un optimisme de sélection ; aucune significativité n'est revendiquée.

Le rapport Train est écrit et figé avant toute prédiction sur Validation. La stratégie retenue est ajustée sur Train complet ; si D gagne, K est choisi par la même CV interne à trois plis sur Train complet, jamais par les scores externes ou Validation. Validation sert à un seul contrôle secondaire de développement avec les cinq métriques de phase 06 et un rapport par classe. Elle a déjà servi à la sélection de phase 06 et **n'est pas un test indépendant**. Aucun résultat de ce contrôle ne relance les expériences.

## Artefacts et reproductibilité

`train_cv.json`, `outer_fold_metrics.csv` et `comparison.csv` sous `docs/results/07_feature_selection/` ; rapport Validation distinct. Le modèle de phase 07 est exclusivement sous `data/models/07_feature_selection/`, ignoré par Git. Tous les fichiers sont créés exclusivement ; aucun écrasement n'est autorisé. Les sources, versions, empreintes, noms de variables et indices de plis sont enregistrés.

Cinq figures PNG à 300 dpi sont régénérées depuis les rapports : comparaison des stratégies, corrélation Train, classement MI, fréquences de sélection, dimension contre F1 macro. Les barres d'erreur représentent l'écart-type des plis ; ce ne sont pas des intervalles de confiance. Les données dérivées restent distinguées du CSV source protégé.

Références : [RepeatedStratifiedKFold](https://scikit-learn.org/1.8/modules/generated/sklearn.model_selection.RepeatedStratifiedKFold.html), [SelectKBest](https://scikit-learn.org/1.8/modules/generated/sklearn.feature_selection.SelectKBest.html), [mutual_info_classif](https://scikit-learn.org/1.8/modules/generated/sklearn.feature_selection.mutual_info_classif.html).
