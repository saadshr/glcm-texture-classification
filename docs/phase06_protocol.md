# Protocole figé — phase 06 : classification

Ce protocole est défini avant l'exécution de la recherche et avant toute évaluation prédictive de Test. Il complète l'audit des 72 caractéristiques : 944 images, huit classes, Train 315, Validation 315, Test 314. Aucun rééchantillonnage ni changement de partition n'est autorisé.

## Données et absence de fuite

Seules les colonnes de `FEATURE_COLUMNS`, dans leur ordre exact, alimentent les modèles. `image_path`, `sha256`, `label` et `partition` sont exclusivement des métadonnées. L'audit initial peut vérifier la structure, les valeurs finies, les distributions et les doublons de toutes les partitions ; ces contrôles ne sont ni une évaluation prédictive de Test ni une source de sélection des paramètres.

Les modèles et les éventuels prétraitements appris sont ajustés exclusivement sur Train. Validation sert à comparer les configurations et les familles. Test reste réservé à un unique appel de prédiction du seul modèle retenu après enregistrement de la décision. Il n'y a aucun réajustement sur Train + Validation. La validation croisée n'est pas nécessaire ici : le jeu Validation fixe est déjà disponible. Aucun résultat de Test ne déclenche de nouvelle recherche.

## Recherche prédéfinie et limitée

Graine : `42`. Toutes les configurations utilisent les 72 caractéristiques inchangées.

- SVM : `Pipeline(StandardScaler(), SVC(kernel="rbf", probability=False, random_state=42))`. Grille cartésienne `C = [0.1, 1, 10, 100]` et `gamma = ["scale", 0.01, 0.1]`, soit 12 configurations. Le scaler est ajusté dans le pipeline sur les seules 315 images Train.
- Random Forest : pipeline sans scaler, `RandomForestClassifier(n_estimators=200, max_features="sqrt", random_state=42, n_jobs=1)`. Grille cartésienne `max_depth = [None, 12]` et `min_samples_leaf = [1, 2, 4]`, soit 6 configurations. Les autres paramètres gardent leurs valeurs par défaut de scikit-learn 1.8.0, consignées dans les résultats.

La métrique primaire est Macro F1 sur Validation. Les égalités sont départagées par Balanced Accuracy décroissante, puis par l'identifiant de configuration croissant (`rf_01` à `rf_06`, `svm_01` à `svm_12`). Ce départage est purement déterministe et n'utilise jamais Test. Une meilleure configuration par famille est présentée, puis un seul gagnant global est retenu.

## Métriques et évaluation finale

Chaque famille est évaluée sur Validation : Accuracy, Precision macro, Recall macro, Macro F1 et Balanced Accuracy, rapport par classe et matrice de confusion. La convention `zero_division=0` est explicite. L'ordre des classes des matrices est conservé dans les JSON. Sur ces huit classes toutes présentes, Recall macro et Balanced Accuracy mesurent la même moyenne des rappels ; leur égalité n'est pas une confirmation statistique indépendante.

Seul le gagnant global reçoit une évaluation sur Test. Un marqueur local est créé exclusivement avant cet appel ; la présence du marqueur ou d'un rapport Test empêche une nouvelle tentative automatique. Une interruption doit être examinée, jamais contournée en supprimant le marqueur. Les figures relisent les rapports figés et ne réexécutent aucune prédiction ni aucun entraînement.

Les mesures sont ponctuelles sur un unique découpage, sans répétitions, intervalles de confiance ni affirmation de supériorité statistique. L'absence de fuite ne concerne que les contenus identiques selon SHA-256. Les quasi-doublons, sources physiques communes, redondances des caractéristiques et attributs perceptifs DTD restent des limites.

## Artefacts et revue

- Code et tests versionnés ; modèles ajustés conservés localement sous `data/models/06_classification/`, ignorés par Git.
- Rapports agrégés versionnés sous `docs/results/06_classification/`, avec empreintes des sources et paramètres.
- PNG de 300 dpi sous `docs/screenshots/06_classification/`, accompagnés de leurs scripts et d'un manifeste de provenance.
- Figures des phases 03–05 régénérées à partir des annotations et de l'exemple synthétique existants : illustrations rétrospectives, pas captures historiques. Aucune image DTD brute n'est ajoutée au dépôt.
- Branche dédiée et Pull Request ouverte pour revue. Aucune fusion dans `main` pendant cette phase.
