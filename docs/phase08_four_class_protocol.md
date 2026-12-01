# Phase 08 — protocole figé de l'expérience complémentaire à quatre classes

## Objectif et limites prévues

Étudier une tâche plus restreinte, sélectionnée selon les performances de reconnaissance sur Train. Le seuil exploratoire d'accuracy **strictement supérieur à 70 %** est un critère de commentaire, jamais un critère pour relancer l'expérience, changer les classes ou les paramètres. La référence à huit classes des phases 06–07 reste principale et intacte.

Base : branche `feat/phase07-feature-selection`, commit `f516310`. Travail uniquement sur `feat/four-class-experiment`, sans fusion. Aucun téléchargement, aucune dépendance installée, aucun recalcul des GLCM ou des caractéristiques, aucune modification d'image, de label, de manifeste ou du CSV source. Les 72 caractéristiques sont conservées, sans sélection de phase 07.

## Étape 1 — sélection des classes sur Train uniquement

Les 315 Train et leurs huit labels d'origine sont utilisés. Aucun tableau numérique Validation n'est chargé à cette étape. Test est ignoré avant conversion numérique, dans toutes les étapes ; aucune image Test n'est ouverte. La lecture séquentielle du CSV unique, les métadonnées de partition et son empreinte globale servent seulement à l'intégrité, selon le même périmètre explicité en phase 07.

Le pipeline de référence est `StandardScaler → SVC(kernel="rbf", C=100, gamma=0.01, random_state=42)`. Il est ajusté dans chaque apprentissage de `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`. Chaque observation reçoit exactement une prédiction hors pli (Out-of-Fold, OOF), sans standardisation préalable au découpage.

Par classe : précision, rappel et F1 moyens et écarts-types d'échantillon (`ddof=1`) sur cinq plis, métriques OOF agrégées, support et nombre de prédictions correctes. Le classement maximise **F1 moyen − 0,5 × écart-type du F1**. Cette pénalité descriptive fixe donne un poids modéré à la stabilité ; elle n'est ni un intervalle de confiance ni un paramètre optimisé. Départage : F1 moyen décroissant, écart-type croissant, nom de classe lexical. Les quatre premières classes sont retenues, sans intervention manuelle et sans consulter Validation.

Les résultats de classement et les quatre noms sont enregistrés avant de comparer les modèles. Les noms originaux et l'ordre initial des lignes restent inchangés ; le sous-ensemble est une vue filtrée en mémoire, sans nouvelle copie d'image ou modification du CSV.

## Étape 2 — comparaison sur le Train filtré

Deux pipelines à paramètres **fixés ici**, sans recherche :

- SVM : le même pipeline à 72 caractéristiques, `C=100`, `gamma=0.01` et graine 42.
- Forêt aléatoire : `RandomForestClassifier(n_estimators=200, max_depth=None, min_samples_leaf=1, max_features="sqrt", random_state=42, n_jobs=1)`, dans un Pipeline sans scaler. Ce choix simple est fixé avant calcul et n'est pas ajusté après lecture des résultats.

Les deux modèles utilisent les mêmes cinq plis stratifiés mélangés avec graine 42 sur les seules observations Train des quatre classes. Moyennes et écarts-types des cinq métriques ; prédictions OOF, matrices de confusion et indices conservés. Sélection du modèle par accuracy moyenne décroissante, puis F1 macro moyen décroissant, puis dispersion de l'accuracy croissante, puis identifiant lexical. Aucun tuning : une CV imbriquée des hyperparamètres n'est donc pas nécessaire.

**Limite importante :** les classes ont été choisies sur le même Train. Cette comparaison conditionnelle ne fournit pas une estimation indépendante de la procédure complète de sélection des classes. La stratification ne garantit pas non plus l'indépendance de quasi-doublons ou de sources physiques communes. Les cinq plis partagent leurs apprentissages ; leurs écarts-types ne sont pas des intervalles de confiance.

## Étape 3 — contrôle Validation unique

Le rapport Train et le modèle gagnant sont figés avant tout chargement des caractéristiques Validation. Seules les lignes Validation des quatre classes choisies sont ensuite converties en valeurs numériques. Le modèle est ajusté sur le Train filtré seulement ; aucun réajustement Train + Validation. Une seule prédiction Validation fournit Accuracy, Precision macro, Recall macro, Macro F1, Balanced Accuracy, rapport par classe et matrice de confusion.

Validation ayant déjà servi aux phases précédentes, ce résultat est un **contrôle secondaire de développement**, pas un test indépendant. Les paramètres SVM proviennent historiquement de phase 06 et sont conditionnels à cette sélection antérieure. Le contraste avec la référence historique à huit classes concerne Validation, jamais un nouveau score Test. Les difficultés, effectifs et classes étant différents, une hausse n'est pas une amélioration directement comparable du problème original.

Un marqueur local réserve l'unique tentative avant ajustement/prédiction. Aucun rapport ou modèle historique n'est remplacé. Une interruption n'autorise pas à effacer le marqueur ou à relancer automatiquement. Si accuracy > 70 %, présenter une expérience complémentaire réussie dans son périmètre restreint. Sinon, y compris exactement 70 %, conserver la référence à huit classes comme référence principale, publier le résultat et ne pas multiplier les essais.

## Livrables et contrôles

Rapports JSON/CSV de classement, prédictions OOF, comparaison Train, sous-ensemble de métadonnées Train/Validation et contrôle Validation sous `docs/results/08_four_class/`. Modèle et marqueur exclusivement sous `data/models/08_four_class/`, ignorés par Git. Création exclusive des sorties, sans écrasement. Empreintes des sources et des artefacts 06–07, versions, graines, indices et noms des classes enregistrés.

Cinq figures à 300 dpi : classement des huit classes, effectifs des quatre classes, comparaison des modèles, confusion Validation, comparaison contextuelle 4/8 classes. Une seconde confusion OOF du modèle retenu peut compléter les figures. Toutes sont tracées depuis les rapports figés, sans nouvel entraînement. Aucun Streamlit, rapport universitaire ou PowerPoint n'est développé pendant cette phase.

Le cas d'intégration existant lisant deux images Test reste désélectionné selon l'autorisation de phase 07 ; les tests existants ne sont pas modifiés. Références techniques : [validation croisée](https://scikit-learn.org/1.8/modules/cross_validation.html), [métriques par classe](https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.precision_recall_fscore_support.html).
