# Phase 08 — expérience complémentaire GLCM à quatre classes

## Bilan et décision

**Cas B : le seuil exploratoire strictement supérieur à 70 % n'est pas atteint.** Le SVM sélectionné sur Train obtient **62,50 % d'exactitude**, soit **100/160** observations Validation correctement classées, et **62,86 % de F1 macro**. Aucune autre combinaison de classes, aucun autre paramètre et aucun autre modèle Validation n'ont été essayés après ce constat.

La référence originale à huit classes reste principale. Cette expérience peut être présentée brièvement à la soutenance comme **résultat exploratoire négatif par rapport au seuil visé**, montrant les limites de la représentation GLCM et la rigueur du protocole ; elle ne doit pas être présentée comme une réussite à plus de 70 % ni comme une amélioration directement comparable de la tâche initiale.

## Protocole et protection des données

Le [protocole](phase08_four_class_protocol.md) a été figé dans le commit `4071be2`, avant tout calcul réel. Le classement des classes et la comparaison Train ont ensuite été enregistrés dans le commit `b8703a5`, avant le chargement des caractéristiques Validation. L'expérience part de `feat/phase07-feature-selection` au commit `f516310`, conserve ses résultats et n'est pas fusionnée dans `main`.

La représentation conserve **72 caractéristiques**, les six descripteurs, la quantification à 16 niveaux et les GLCM existantes. Les caractéristiques sont lues dans le CSV source déjà calculé ; aucune image ni GLCM n'est recalculée. Les labels, images, annotations, manifestes, partitions et artefacts 06–07 restent intacts. Les sous-ensembles sont des filtres en mémoire ; les CSV ajoutés ici ne contiennent que des métadonnées ou résultats dérivés, pas de copie du CSV de caractéristiques.

Seuls les **315 Train** sont convertis numériquement pour le classement. Les lignes Validation ne sont chargées qu'après la décision Train, et uniquement pour les quatre classes retenues. Les lignes Test sont ignorées avant conversion numérique, sans ouverture d'image Test, sans sélection ni prédiction Test. Le contrôle de l'empreinte globale du CSV et de ses métadonnées reste un audit d'intégrité, pas une nouvelle analyse de Test.

## Classement des huit classes sur Train

Le SVM de référence à huit classes utilise `StandardScaler → SVC(kernel="rbf", C=100, gamma=0.01, random_state=42)`. Chaque scaler est ajusté uniquement dans l'apprentissage de cinq plis stratifiés mélangés, graine 42. Chacune des 315 observations reçoit exactement une prédiction hors pli (Out-of-Fold, OOF).

La règle préalable classe les catégories par **F1 moyen − 0,5 × écart-type du F1**, puis départage par F1 moyen, dispersion et nom lexical. La pénalité 0,5 est une heuristique fixée avant analyse, pas un intervalle de confiance ni une valeur optimisée pour atteindre 70 %. Les chiffres ci-dessous sont des moyennes et écarts-types d'échantillon sur cinq plis ; les nombres corrects sont cumulés sur les prédictions OOF uniques.

1. **`knitted` — retenue :** F1 moyen 64,51 ± 14,77 %, précision moyenne 62,22 %, rappel moyen 70,00 %, score pénalisé 57,13 %, 28/40 prédictions OOF correctes.

2. **`cracked` — retenue :** F1 moyen 60,04 ± 6,29 %, précision moyenne 60,02 %, rappel moyen 62,50 %, score pénalisé 56,89 %, 25/40 prédictions OOF correctes.

3. **`striped` — retenue :** F1 moyen 60,72 ± 17,57 %, précision moyenne 68,83 %, rappel moyen 65,00 %, score pénalisé 51,94 %, 26/40 prédictions OOF correctes.

4. **`fibrous` — retenue :** F1 moyen 49,45 ± 8,80 %, précision moyenne 46,89 %, rappel moyen 55,00 %, score pénalisé 45,04 %, 22/40 prédictions OOF correctes.

5. **`banded` — non retenue :** F1 moyen 56,55 ± 24,13 %, précision moyenne 61,39 %, rappel moyen 55,00 %, score pénalisé 44,49 %, 22/40 prédictions OOF correctes.

6. **`chequered` — non retenue :** F1 moyen 42,63 ± 10,17 %, précision moyenne 41,06 %, rappel moyen 45,00 %, score pénalisé 37,54 %, 18/40 prédictions OOF correctes.

7. **`woven` — non retenue :** F1 moyen 41,41 ± 24,54 %, précision moyenne 56,07 %, rappel moyen 35,00 %, score pénalisé 29,14 %, 14/40 prédictions OOF correctes.

8. **`dotted` — non retenue :** F1 moyen 42,45 ± 27,44 %, précision moyenne 45,43 %, rappel moyen 40,00 %, score pénalisé 28,74 %, 14/35 prédictions OOF correctes.

Les classes retenues sont donc **`knitted`, `cracked`, `striped`, `fibrous`**. `fibrous` a un F1 moyen inférieur à `banded`, mais sa dispersion est beaucoup plus faible : son score pénalisé est 45,04 % contre 44,49 %. La marge est petite ; cette composition ne doit pas être décrite comme universellement stable ou comme le meilleur sous-ensemble possible parmi toutes les combinaisons. Les quatre noms ne résultent pas d'une lecture des résultats Validation ou Test.

Le [classement CSV](results/08_four_class/class_ranking.csv) fournit les valeurs complètes et dispersions de précision/rappel/F1. Le [rapport de sélection](results/08_four_class/class_selection.json) ajoute les métriques OOF agrégées, la matrice à huit classes, les plis, versions et empreintes. Les [315 prédictions OOF](results/08_four_class/eight_class_oof_predictions.csv) sont conservées pour la traçabilité. Le F1 moyen par pli et le F1 calculé sur toutes les prédictions OOF ne sont pas nécessairement égaux.

![Classement Train et stabilité](screenshots/08_four_class/classement_huit_classes_train.png)

## Sous-ensemble expérimental

Les quatre catégories ont chacune **40 Train et 40 Validation** : **160 Train et 160 Validation**, sans déplacement, redistribution ou changement de label. Les [métadonnées Train](results/08_four_class/subset_train.csv) et [Validation](results/08_four_class/subset_validation.csv) conservent chemins relatifs, labels, partitions et SHA-256. Les deux ensembles n'ont aucun SHA-256 commun. Aucun sous-ensemble Test n'est créé et les 944 références du manifeste original restent inchangées.

![Effectifs conservés du sous-ensemble](screenshots/08_four_class/repartition_quatre_classes.png)

## Comparaison des modèles sur Train filtré

Les deux modèles utilisent les mêmes cinq plis stratifiés, graine 42, sur les seules 160 observations Train retenues. Aucun hyperparamètre n'est recherché :

- SVM : `C=100`, `gamma=0.01`, noyau RBF, graine 42, StandardScaler ajusté dans chacun des apprentissages de 128 observations.
- Forêt : 200 arbres, `max_depth=None`, `min_samples_leaf=1`, `max_features="sqrt"`, `random_state=42`, `n_jobs=1`, sans scaler. Ces valeurs sont fixées dans le protocole, pas choisies après mesure.

Moyennes ± écarts-types sur les cinq plis :

- **SVM RBF :** exactitude **66,88 ± 3,56 %**, précision macro 68,31 ± 4,49 %, rappel macro 66,88 ± 3,56 %, F1 macro **66,74 ± 4,00 %**, exactitude équilibrée 66,88 ± 3,56 %.
- **Forêt aléatoire :** exactitude **59,38 ± 9,38 %**, précision macro 60,92 ± 8,95 %, rappel macro 59,38 ± 9,38 %, F1 macro **59,17 ± 8,69 %**, exactitude équilibrée 59,38 ± 9,38 %.

Le **SVM** est retenu selon l'accuracy moyenne, puis les départages prévus. La [comparaison CSV](results/08_four_class/model_comparison.csv) et le [rapport Train](results/08_four_class/train_comparison.json) conservent les valeurs complètes, les plis, prédictions et matrices OOF des deux modèles.

**Limite :** la sélection des classes utilise déjà les résultats OOF sur Train. Cette nouvelle CV est conditionnelle au sous-ensemble ainsi choisi et ne constitue pas une estimation indépendante de toute la procédure. Les écarts-types des plis ne sont pas des intervalles de confiance. Les paramètres SVM restent aussi conditionnels au choix historique de phase 06, qui avait utilisé Validation.

![Comparaison conditionnelle SVM et forêt sur Train](screenshots/08_four_class/comparaison_modeles_train.png)

## Contrôle Validation unique

Après la décision figée, le SVM est ajusté sur les **160 Train seulement**. Son scaler voit exactement 160 observations et 72 colonnes. Une seule prédiction est effectuée sur les **160 Validation** retenues ; aucun réajustement Train + Validation. Un marqueur local réserve cette tentative et empêche toute relance automatique.

- **Exactitude : 62,50 %.**
- **Précision macro : 64,61 %.**
- **Rappel macro : 62,50 %.**
- **F1 macro : 62,86 %.**
- **Exactitude équilibrée : 62,50 %.**

Le [rapport Validation](results/08_four_class/validation.json) conserve ces mesures, les effectifs, le rapport par classe et la matrice. Validation ayant déjà été utilisée dans les phases 06–07, il s'agit d'un **contrôle secondaire de développement**, pas d'un test indépendant. La forêt n'est pas évaluée sur Validation : seule la décision prise sur Train reçoit ce contrôle.

Les deux matrices ci-dessous concernent le SVM retenu ; ordre des lignes réelles et colonnes prédites : `knitted`, `cracked`, `striped`, `fibrous`.

![Confusion Train hors pli du SVM retenu](screenshots/08_four_class/matrice_confusion_train_oof.png)

![Confusion Validation unique du SVM retenu](screenshots/08_four_class/matrice_confusion_validation.png)

Train OOF compte **107/160** prédictions correctes ; Validation **100/160**. Sur Validation, `cracked` est prédit `fibrous` dans 13/40 cas, et `fibrous` est prédit `knitted` dans 10/40 cas. Ces confusions persistent malgré la restriction à quatre classes. Le rappel de `knitted` vaut 70 %, celui de chacune des trois autres classes 60 %. Ces observations ne déclenchent aucune modification du protocole ni nouvelle recherche.

## Comparaison contextuelle avec huit classes

La référence historique SVM à huit classes donne **51,43 % d'exactitude et 51,05 % de F1 macro sur 315 Validation**. L'expérience à quatre classes donne **62,50 % et 62,86 % sur 160 Validation**. Ce contraste ne démontre pas un progrès sur le problème initial : les classes, les observations retenues et le nombre de décisions possibles sont différents, et les quatre classes ont été sélectionnées pour leur reconnaissance sur Train. Le taux théorique d'un choix uniforme serait 12,5 % pour huit classes et 25 % pour quatre ; ces valeurs théoriques ne sont pas des modèles évalués.

Aucun score Test historique n'est mélangé à cette comparaison Validation, et aucun nouveau score Test n'est produit.

![Deux tâches différentes, comparaison de contexte seulement](screenshots/08_four_class/comparaison_contextuelle_quatre_huit_classes.png)

## Reproduction, tests et artefacts

Les commandes suivantes ont déjà été exécutées, dans cet ordre ; elles refusent les sorties ou le marqueur existants :

```powershell
& .\.venv\Scripts\python.exe -m scripts.experiment_four_class --stage train
& .\.venv\Scripts\python.exe -m scripts.experiment_four_class --stage validation
$env:MPLBACKEND = "Agg"
& .\.venv\Scripts\python.exe -m scripts.experiment_four_class --stage figures
```

Pour reproduire uniquement les six PNG depuis les rapports figés, sans entraînement ni nouvelle prédiction, choisir un répertoire neuf :

```powershell
& .\.venv\Scripts\python.exe -m scripts.plot_four_class --output data/generated/08_four_class/figures_reproduites
```

Le [manifeste des figures](screenshots/08_four_class/manifest_figures.json) conserve quatre empreintes de sources distinctes, les dimensions, les empreintes PNG et la résolution d'export **300 dpi**. Les cinq figures demandées sont présentes ; la confusion Train OOF fournit la sixième. Elles sont inspectées visuellement et restent des figures de résultats, pas des captures artificielles de terminal. Aucun paquet n'a été installé.

La suite compte **215 tests réussis, un cas désélectionné** conformément à l'autorisation de ne pas lire les images Test, et un avertissement externe anyio. Les seize nouveaux cas vérifient le classement, la stabilité, la couverture OOF exactement une fois, les rôles des partitions, les scalers, l'absence de fuite, la préservation des entrées, le refus de convertir les autres partitions, le seuil strict et le marqueur de tentative unique. Le rendu des figures est testé sans `fit` ni `predict`.

```powershell
& .\.venv\Scripts\python.exe -m pytest -q --deselect 'tests/test_feature_extraction.py::test_two_real_images_per_partition_are_finite_reproducible_and_unchanged[test]'
```

Modèle et marqueur de phase 08 sont locaux sous `data/models/08_four_class/`, ignorés par Git. Les rapports et modèles 06–07 ainsi que les sources restent protégés par empreintes. Les résultats originaux ne sont ni remplacés ni requalifiés.

## Recommandation pour la soutenance et arrêt

**Présenter cette expérience brièvement, comme une limite expérimentale documentée.** Elle montre que réduire le nombre de classes selon une règle Train reproductible améliore le score apparent sur une tâche plus étroite, sans atteindre l'objectif de 70 % et sans établir un gain sur la tâche initiale. Les résultats à huit classes doivent rester la référence principale ; les deux résultats sont conservés, sans masquer le négatif.

La petite taille des ensembles, la réutilisation de Validation, la sélection des classes sur Train et les quasi-doublons non détectés limitent la généralisation. Les GLCM globales conservent leurs limites d'échelle, d'orientation et de représentation géométrique des motifs. Aucun nouvel essai n'est lancé pour forcer le seuil. Aucun Streamlit, rapport universitaire ou PowerPoint n'est commencé. La branche reste séparée et n'est pas fusionnée.
