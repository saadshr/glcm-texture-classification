# Audit final scientifique et d'ingénierie — phase 10A

## Verdict et décision

Le projet constitue une base traçable pour préparer le futur rapport d'ingénieur sur la **classification d'images numériques en utilisant les matrices de cooccurrence**. Les paramètres, partitions, conventions et résultats sont vérifiables. Les données expérimentales et les résultats historiques restent intacts. Ce dossier est un **audit préparatoire**, pas le rapport universitaire, un PowerPoint ou une nouvelle expérience ML.

La rédaction pourra s'appuyer sur les preuves existantes, sous réserve de validation des étudiants et de la prise en compte des réserves ci-dessous. Aucun résultat ne permet d'annoncer une classification générale des matériaux ou des sols, une accuracy supérieure à 70 % ou une supériorité statistique démontrée de la réduction des caractéristiques.

## Audit Git

- Base vérifiée : `main` et `origin/main` à `d8b3124a844157d5ca5edb357654d31a2a8737f5`, état propre avant modification.
- PR #5 intégrée par merge, sans squash/rebase ; quatre commits de phase 09 accessibles : `c9839a0`, `4076b35`, `bb73dde`, `6bf5baf`.
- Branche d'audit : `feat/final-scientific-audit`, créée depuis cette base. Les branches existantes sont préservées.
- Le correctif de traduction `6e4b03b` reste uniquement sur la branche locale Streamlit. Il n'est pas intégré à cette base ni à cet audit.
- L'audit ajoute seulement documentation, illustrations et scripts de vérification. Aucune modification de `main` ou de code scientifique, aucun force push, aucune suppression de branche.

## Bilan par phase

**Dataset et qualité des données.** Les 960 chemins officiels comprennent seize paires identiques, dont huit inter-partitions. Le manifeste dérivé conserve 944 contenus exacts uniques, 315/315/314, avec zéro recouvrement de SHA-256. L'audit actuel revalide les métadonnées et annotations sans relire Test ; il ne prétend pas redémontrer la lisibilité de toutes les images. Les quasi-doublons restent hors garantie.

**Prétraitement et GLCM.** Lecture BGR uint8, conversion explicite, quantification `gray // 16`, GLCM 16 × 16 × 3 × 4. L'exemple 4 × 4 vérifie indépendamment les douze comptages, C+Cᵀ et les sommes. Les arrondis produisent deux configurations diagonales dupliquées. Le choix de paramètres est un compromis justifié, pas un optimum mesuré.

**Caractéristiques.** Six formules conformes, variance marginale des lignes, entropie en bits, corrélation constante à zéro par convention. 72 colonnes ordonnées et quatre métadonnées séparées. Contrôles explicites des entrées, normalisation et valeurs finies.

L'audit distingue aussi une dépendance algébrique des GLCM symétriques : `contraste = 2 × variance × (1 − corrélation)`, aux arrondis près. Cette redondance non linéaire n'est pas une colonne exactement dupliquée et ne démontre pas qu'une suppression améliorerait la classification. Les six descripteurs existants restent intacts.

**Phase 06.** Deux familles et 18 configurations ajustées seulement sur Train ; choix sur Validation, sans CV dans cette phase. Le seul Test SVM historique demeure **53,50 % d'exactitude, 52,91 % de F1 macro**. Aucun Test forêt ni nouvelle évaluation Test.

**Phase 07.** Quatre stratégies sur les mêmes quinze plis Train. B, 60 colonnes, obtient le meilleur F1 macro moyen CV, **53,02 ± 3,72 %**, mais le contrôle Validation de **49,92 %** ne confirme pas le gain face aux **51,05 %** historiques. Corrélation, doublon exact et utilité prédictive sont trois notions distinctes.

**Phase 08.** Classes `knitted`, `cracked`, `striped`, `fibrous`, sélectionnées sur Train ; 160 Train et 160 Validation. SVM Train CV **66,88 ± 3,56 % d'exactitude**. Contrôle Validation **62,50 % / 62,86 % F1 macro**, **100/160** correctes. Le seuil >70 % n'est pas atteint et la comparaison avec huit classes n'établit pas un progrès équivalent.

**Phase 09.** Huit vues, fonctions existantes réutilisées, inférence SVM historique vérifiée, rapports figés et états indisponibles explicites. La forêt ne possède pas d'artefact d'inférence. La traduction automatique doit être désactivée tant que son correctif n'est pas intégré. Les vingt captures existantes restent authentiques et conservées.

## Résultats comparés et interprétation

Le [tableau scientifique complet en CSV](comparaison_resultats_historiques.csv) distingue phase, modèle, tâche, partition, effectif, exactitude, précision/rappel/F1 macro et exactitude équilibrée. Il reprend les valeurs stockées ; les moyennes absentes d'un résumé ne sont pas recalculées, et les champs vides ne signifient pas zéro. Les écarts-types de F1 sont inclus lorsqu'ils sont publiés. Le Test huit classes et la Validation quatre classes occupent des lignes distinctes.

Les scores et écarts-types du CSV sont sur l'échelle 0–1 ; les textes et graphiques les présentent en pourcentage. Les arrondis d'affichage ne modifient pas les valeurs sources.

Les limites sont classées dans l'[audit scientifique](audit_scientifique.md) : observations mesurées, propriétés mathématiques, explications plausibles et hypothèses demandant une expérience. Aucune contribution quantitative des facteurs couleur, éclairage, échelle ou quantification aux erreurs n'est inventée.

## Deux collections d'illustrations

- [Collection rapport](rapport/README.md) : **19 PNG**, dont exemples synthétiques, matrices complètes, décalages, six formules, vecteur, schémas, résultats historiques et vraie capture d'interface.
- [Collection soutenance](presentation/README.md) : **9 PNG**, plus visuels, avec schémas lisibles, comparaisons simples et un rappel explicite des limites.
- [Manifeste global](manifest_figures.json) : chemins, dimensions, DPI réels, SHA-256, nature, méthode, sources et emplacements conseillés.

Les copies historiques gardent leurs pixels et leur provenance. Les illustrations nouvelles du rapport sont en 300 dpi ; les figures de présentation sont en 2560 × 1440, sauf la capture qui garde sa résolution native. Les deux collections réemploient volontairement la même capture d'accueil pour rester utilisables séparément, sans inventer une seconde capture. Les exemples sont explicitement synthétiques, aucun nouveau PNG ne provient d'une image Test.

Figures prioritaires du rapport : architecture générale, distribution, comptage des paires, GLCM orientée/symétrique/normalisée, six descripteurs, vecteur 72, confusion huit classes et comparaison de sélection. Pour l'oral : chaîne, partitions, comparaison du prétraitement, construction GLCM, résultat principal et limites des phases 07–08. Les README de collection détaillent chaque usage.

## Vérifications exécutées

La suite autorisée retrouve **244 tests réussis et un cas explicitement désélectionné**, sans modification de tests historiques. Le garde couvre 320 chemins Test officiels/dérivés et détecte **zéro tentative d'ouverture**. Les ajustements des tests unitaires portent sur leurs fixtures synthétiques ; aucun modèle réel n'est réentraîné et aucune métrique ou prédiction historique n'est recalculée. L'avertissement AnyIO est externe et documenté.

Les empreintes des modèles sélectionnés, du CSV local et des rapports chaînés sont conformes. Les trois pickles ont été inspectés sans inférence : scaler 315/315/160, SVM C=100 et gamma=0,01, sélection B avant scaler. Les images des deux collections sont lues et vérifiées, et les figures historiques sont confrontées à leurs manifestes. La préservation finale des fichiers existants et du brut est consignée dans [verification_audit.json](verification_audit.json).

## Réserves et informations manquantes

1. États de branche et mentions « non fusionné » conservés dans les récits historiques ; le README courant doit être interprété à la date du merge.
2. Correctif de traduction encore local, à décider séparément avant une démonstration.
3. Portabilité de l'inférence conditionnelle aux pickles de confiance et versions compatibles ; pas de modèle forêt d'inférence sauvegardé.
4. Validation réutilisée, petite taille d'échantillon, sélection de classes conditionnelle et absence d'audit de quasi-doublons.
5. Modèle ENSAM, cahier des charges officiel, auteurs/contributions, encadrant, filière, année, dates, durée institutionnelle et normes bibliographiques à fournir par les étudiants.

Les réserves sont détaillées dans l'[audit de cohérence](audit_coherence_documentaire.md), l'[audit technique](audit_technique.md) et l'[audit Streamlit](audit_streamlit.md). Les [plans de rapport](plan_rapport_recommande.md) et [de soutenance](plan_presentation_recommande.md) restent des propositions à adapter, sans rédaction du livrable universitaire ni création d'un fichier de diapositives.
