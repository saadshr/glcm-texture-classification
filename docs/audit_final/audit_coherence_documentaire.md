# Audit de cohérence documentaire

## Méthode et portée

Comparaison du README, des documents dataset et phases 06–09, du code, des JSON/CSV et manifestes de figures, avec leurs empreintes. Les sources restent intactes : les écarts sont consignés ici, pas corrigés dans des résultats publiés. L'état Git observé est celui du merge `d8b3124a844157d5ca5edb357654d31a2a8737f5`.

## Éléments concordants

- 960 chemins officiels, 16 paires exactes dont huit inter-partitions ; manifeste expérimental de 944 contenus uniques, 315/315/314.
- Quantification fixe `gray // 16`, douze matrices 16 × 16, six descripteurs et 72 colonnes dans le même ordre.
- Corrélation nulle par convention pour les marges constantes, variance marginale des lignes et entropie en bits ; ASM distinct d'Energy.
- Test historique SVM huit classes : 53,50 % / 52,91 % F1 macro. Pas de Test forêt.
- Phase 07 : B gagne en moyenne CV sans confirmation sur Validation ; égalité des colonnes vérifiée historiquement sur Train + Validation, pas Test.
- Quatre classes : 160 Train / 160 Validation, 62,50 % / 62,86 % F1 macro, 100/160 et objectif >70 % non atteint.
- Application en lecture seule des résultats, avec vraie inférence conditionnelle aux artefacts ; aucune forêt d'inférence sauvegardée annoncée.

## Écarts ou formulations à traiter avant le rapport universitaire

### D01 — État Git dans les récits historiques

`docs/phase08_four_class_results.md` indique encore que la branche n'est pas fusionnée et que Streamlit n'est pas commencé. C'était l'état de cette phase, mais ce n'est plus l'état courant après PR #4 puis PR #5. Le README racine décrit la phase 09 « proposée en Pull Request sans fusion », alors que PR #5 est fusionnée. **Action recommandée ultérieure :** ajouter un état courant daté ou une note historique, sans réécrire les résultats de la phase. L'audit ne modifie pas ces fichiers.

### D02 — Plan dataset initial et jeu expérimental dérivé

`docs/dataset_plan.md` et `data/README.md` conservent l'histoire de l'audit officiel bloqué et des 960 chemins. Il faut les lire avec `docs/data_cleaning_report.md` et le manifeste propre. Pour le rapport, distinguer explicitement « audit officiel initial » et « expérience dérivée sans doublons exacts » ; ne pas remplacer l'un par l'autre et ne pas revendiquer l'indépendance des quasi-doublons.

### D03 — Correctif de traduction non intégré

Le commit `6e4b03b` reste local sur `feat/phase09-streamlit-dashboard`, en avance d'un commit sur son remote. Le HEAD de PR #5 était explicitement limité à `6bf5baf`. Le correctif de langue n'apparaît donc pas dans `main`. **Priorité de démonstration :** décision séparée sur sa publication/intégration ou désactivation explicite de la traduction dans le navigateur. Aucune intégration automatique pendant cet audit.

### D04 — Effectifs de tests selon la date

Les documents de phase 07 annoncent 199 réussites, ceux de phase 08 215, puis phase 09 244. Il s'agit de suites à différents stades, pas de trois résultats contradictoires d'une même version. L'audit 10A retrouve 244 réussites et un cas désélectionné sans modifier de test. L'avertissement externe AnyIO est conservé dans le bilan. Ne pas présenter les anciens chiffres comme l'état courant.

### D05 — Vocabulaire du sujet et du dataset

Le sujet concerne des textures d'images. Les exemples d'application à des matériaux sont une motivation possible ; DTD encode des attributs perceptifs, pas une identification chimique/physique de matériaux, et encore moins une classification de sols. Employer le sujet exact fourni et les huit labels d'origine. Les identifiants de code restent en anglais.

### D06 — « 60 caractéristiques » et interface du modèle

La variante B reçoit 72 colonnes dans son Pipeline, en sélectionne 60 avant scaler/SVM. Le SVM de référence interactif à huit classes reste à 72 entrées. Une phrase « le projet utilise maintenant 60 caractéristiques » serait trompeuse. Les réductions C/D varient selon le pli ; ne pas inventer une sélection finale unique pour ces variantes.

### D07 — Portée des scores et des comparaisons

Ne pas comparer 62,50 % Validation quatre classes à 53,50 % Test huit classes comme un gain équivalent. Le tableau comparatif doit toujours afficher tâche, partition, effectif et nature du contrôle. Validation est réutilisée en développement ; CV après sélection des classes reste conditionnelle. Les écarts-types de plis ne sont pas des intervalles de confiance.

### D08 — Figures et captures

Les PNG scientifiques historiques gardent leurs 300 dpi et leur provenance. Les captures Streamlit gardent leur résolution native ; les qualifier artificiellement de 300 dpi ne créerait aucun détail. La capture de l'accueil réutilisée dans les deux collections est une copie vérifiée, pas un nouveau screenshot. Les nouveaux motifs géométriques sont explicitement synthétiques et distincts de l'exemple sinusoïdal applicatif.

### D09 — Garantie d'accès à Test

« Aucun accès aux images Test pendant cet audit » est vérifié par le garde des tests et par la nature des scripts. L'application bloque les empreintes Test expérimentales connues, pas toute image Test réencodée ou tout contenu visuellement proche. L'extraction historique des caractéristiques et l'audit de préparation avaient nécessairement lu les originaux à leur époque ; ne pas étendre rétroactivement l'interdiction actuelle à toutes les phases passées.

## Informations à obtenir des étudiants

Le modèle ENSAM officiel, le cahier des charges du professeur, la longueur attendue, les auteurs et leurs contributions, l'encadrant, l'intitulé de filière, l'année universitaire, la date de soutenance et le style bibliographique ne sont pas fournis. La durée 10–15 minutes est une cible donnée par la demande, pas une règle institutionnelle vérifiée. La machine de démonstration et la disponibilité des modèles locaux doivent être confirmées. Ces éléments seront examinés dans la phase suivante, sans installation de skill ENSAM ici.

## Décision documentaire

Le projet est suffisamment traçable pour préparer la rédaction, **sous réserve des points ci-dessus et de validation humaine**. Les chiffres scientifiques ne demandent pas de correction. Les états temporels et limites doivent accompagner les illustrations ; aucun nouveau résultat ne doit être fabriqué pour combler une rubrique du futur rapport.
