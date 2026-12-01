# Audit de l'application Streamlit — phase 09

## Version réellement auditée

La PR #5 est fusionnée dans `main` au commit `d8b3124a844157d5ca5edb357654d31a2a8737f5`. L'audit porte sur cette version, pas sur le correctif de traduction `6e4b03b` conservé localement sur `feat/phase09-streamlit-dashboard`. Ce correctif et sa documentation ne sont ni perdus ni intégrés implicitement.

## Huit pages et finalités pédagogiques

1. **Tableau de bord** : projet, pipeline, effectifs, 53,50 % / 52,91 % Test historique et comparaison Validation distincte. Les KPI fixes sont cohérents avec les métadonnées vérifiées.
2. **Dataset** : effectifs par classe/partition, trois aperçus Train au maximum et tableau des métadonnées Train ou Validation. L'onglet Validation change les métadonnées, pas les aperçus d'image. Test n'est utilisé que pour les effectifs et empreintes de blocage.
3. **Prétraitement** : image RGB, gris, quantification, histogrammes et informations de dimensions. Le RGB de visualisation est reconstruit depuis le BGR décodé ; les calculs conservent la convention historique.
4. **GLCM** : d=1/2/3 et quatre angles, C orientée, C+Cᵀ, normalisation, déplacements entiers, somme et tableau 16 × 16. Comparaison directionnelle à échelle commune ; redondance diagonale signalée.
5. **Caractéristiques** : six formules et valeurs par configuration, tableau des 72 colonnes, ordre historique et export de l'image importée. Aucun export ne remplace le CSV scientifique local.
6. **Classification** : bouton explicite pour la vraie inférence des SVM huit ou quatre classes, vérification des artefacts, résultats en session. Pas de lancement automatique, pas de nouvel entraînement, pas d'accuracy attribuée à un import.
7. **Résultats historiques** : rapports des phases 06, 07 et 08 en lecture seule ; métriques, CV, confusions et limites. Le code de cette vue ne fait ni `fit` ni `predict`.
8. **Méthodologie et limites** : contexte universitaire, références, propriétés des GLCM, limites mesurées et pistes non exécutées. Pas d'attribution quantitative des erreurs à la couleur ou à la quantification.

## Architecture et réutilisation

`app.py` construit des pages appelables avec `st.Page` et `st.navigation`, puis une sidebar partagée. `streamlit_app/config.py` garde les chemins autorisés et conventions. Les services séparent les métadonnées, le décodage/calcul et l'inférence ; `ui.py` et `charts.py` assurent une présentation commune. Le thème natif est complété par un CSS limité ; aucun calcul scientifique n'est dupliqué dans les vues.

`image_service.analyze` appelle les fonctions existantes `to_grayscale`, `quantize_grayscale`, `compute_glcm` et `extract_glcm_features`. L'aplatissement C et `FEATURE_COLUMNS` donnent les 72 entrées attendues par le Pipeline. Les paramètres d'affichage ne changent pas les matrices transmises au SVM : le modèle reçoit toujours les douze configurations historiques.

## Intégrité et disponibilité de l'inférence

Le service d'inférence impose des chemins de modèle fixes et vérifie le SHA-256 contre le rapport, la version scikit-learn, la structure Pipeline, StandardScaler/SVC, dimensions, effectif du scaler, classes et paramètres. Le modèle quatre classes est relié à ses rapports Train par empreintes. Une incompatibilité produit un état indisponible ; aucun `fit`, `predict_proba`, softmax ou modèle de remplacement n'est exécuté.

Les scores affichés viennent de `decision_function`, associés aux classes de l'estimateur. Ils sont non calibrés et ne constituent pas des probabilités fiables. La classe vient de `predict`, pas d'un argmax reconstruit. La forêt possède uniquement des rapports historiques dans l'application, pas d'artefact d'inférence annoncé à tort.

## Données Test et limites du garde

Les chemins d'aperçu doivent être des références Train du manifeste et rester dans le répertoire prévu. Les empreintes des fichiers Train affichés sont vérifiées. Le CSV local des caractéristiques n'est jamais chargé par l'application. Le service d'import bloque, avant décodage, une empreinte identique à l'une des 314 images Test expérimentales du manifeste.

Ce garde n'est pas un détecteur de similitude : une image réencodée ou capturée autrement peut échapper au SHA-256. Les six chemins Test officiels non retenus dans le manifeste expérimental ne sont pas explicitement listés par ce garde ; lorsqu'ils sont des copies exactes d'un contenu réservé, le hash peut néanmoins être identique. **Ne pas prétendre à un pare-feu universel contre tout contenu Test.** Le respect du protocole par les utilisateurs reste requis. Aucune de ces images n'est importée pendant l'audit.

## Performance et sécurité observables

Le décodage contrôle extension et format JPEG/PNG, taille maximale de 8 Mio et 4 millions de pixels, minimum 4 × 4, fichiers invalides et images démesurées. Aucun import de pickle utilisateur. Caches `st.cache_data` bornés pour rapports/calculs/aperçus et `st.cache_resource` pour les pipelines ; session propre à l'import courant. Les rapports sont invalidés par taille/date de modification, sans rechargement complet du dataset à chaque interaction.

Le lecteur de manifeste vérifie principalement le schéma, les 944 lignes et SHA-256 uniques ; il ne remplace pas l'audit complet des classes, effectifs et provenance effectué hors interface. Les fichiers du dépôt restent une source de confiance. Le serveur est configuré sur `127.0.0.1`, pas comme service public authentifié. Quelques outils natifs de Streamlit ou du navigateur peuvent rester en anglais.

## Rendu, captures et problème de traduction

Les vingt captures réelles de phase 09 sont vérifiées par SHA-256 contre leur manifeste. L'audit en sélectionne l'accueil, **sans modifier ses pixels ni prétendre à une nouvelle capture**. Les huit vues sont également couvertes par les tests AppTest exécutés pendant l'audit. Le contrôle tablette et les parcours Playwright figurent dans le rapport historique de phase 09 ; ils ne prouvent pas un rendu parfait sur tous les navigateurs.

La version `main` n'inclut pas la déclaration `lang="fr"`/`translate="no"` du correctif local. Une traduction automatique du navigateur peut perturber le DOM React et provoquer l'erreur `insertBefore` déjà signalée. Pour la démonstration, désactiver la traduction de cette adresse et afficher l'original. L'intégration du correctif doit être décidée et revue séparément ; l'audit ne le cherry-pick pas.

L'exemple par défaut 256 × 256 est une texture sinusoïdale volontairement douce, sans label : son aspect visuellement flou n'établit pas un filtre de flou dans le pipeline. Les nouvelles illustrations géométriques de cet audit sont distinctes, explicitement synthétiques et ne remplacent pas cet exemple applicatif.

## Bilan

L'application permet une démonstration pédagogique reproductible des calculs et des résultats disponibles. La prédiction reste conditionnelle à la présence des modèles de confiance locaux. Les images, rapports, CSV, marqueurs et modèles historiques ne sont jamais réécrits. Les réserves majeures avant soutenance sont la traduction automatique, la disponibilité des artefacts sur la machine de démonstration et l'explication des différences entre les protocoles huit et quatre classes.
