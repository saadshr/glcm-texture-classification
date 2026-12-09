# Refonte visuelle — Scientific Research Lab

## Périmètre

Refonte de présentation des huit pages, directement sur `main`. Palette ivoire `#F8F5EF`, graphite `#29262F`, violet `#7355B7`, lavande `#EEE8F5` et ambre `#B96C26`. L’accueil associe une composition éditoriale et un symbole matriciel schématique ; ce symbole n’est pas une mesure scientifique. La navigation est organisée en Collection, Analyse et Interprétation. Les indicateurs utilisent des séparateurs fins, les pages une ligne de contexte et les graphiques une palette scientifique commune.

La galerie Train précède la distribution du dataset. Les six descripteurs disposent de panneaux contenant valeurs, formules et interprétations. Les vues Prétraitement, Classification, Résultats et Limites conservent leurs contrôles et bénéficient du thème et de la hiérarchie communs. Aucune fonctionnalité scientifique n’est réécrite.

## Conservation scientifique

Les six descripteurs restent ASM, contraste, corrélation, variance, IDM et entropie. Energy et Dissimilarity ne sont pas ajoutés. Le package `glcm_texture`, les services d’analyse et d’inférence, les modèles, paramètres, CSV, manifestes, images, rapports historiques et conclusions sont préservés. Les couleurs RGB des histogrammes restent sémantiques, distinctes de la couleur principale du thème.

Les résultats huit classes Test et quatre classes Validation restent séparés. Aucun entraînement, aucune nouvelle prédiction historique et aucune nouvelle évaluation Test ne sont réalisés. Les tests autorisés comprennent des modèles sur fixtures synthétiques ; ils ne relancent pas les expériences historiques.

## Outils et références

Skills appliqués : `developing-with-streamlit` (documentation locale Streamlit 1.57), `streamlit-dashboard-quality`, `frontend-design-intelligence`, `build-dashboard`, `data-visualization` et `high-resolution-showcase`. Aucune installation de skill ni de dépendance. La recherche UX via le wrapper configuré a échoué sur un refus d’accès au répertoire de références ; les principes locaux et la revue réelle du navigateur ont servi de référence. Aucun contournement du chemin protégé.

## Validation

- Suite autorisée : **244 tests réussis**, **1 désélectionné**, deux avertissements d’environnement (AnyIO et détection des cœurs Windows).
- Cas exclu, inchangé : `tests/test_feature_extraction.py::test_two_real_images_per_partition_are_finite_reproducible_and_unchanged[test]`.
- Playwright : huit pages à 1920 × 1080 et à 390 × 844, sans exception applicative ni débordement horizontal de document détecté.
- Import d’un PNG synthétique 64 × 64 : dimensions et conversion affichées correctement ; changement de mode de prétraitement vérifié.
- GLCM : orientation 45° et comptage orienté vérifiés dans le navigateur ; somme normalisée 1 et dimensions 16 × 16 conservées.
- Huit captures natives DPR 2 ; deux mockups avec preuve de conservation des pixels intérieurs.
- Portfolio : deux WebP complémentaires, carte et lecteur modal vérifiés à 1440 et 390 pixels, proportions conservées et sans débordement du modal.

Ces vérifications ne constituent pas une certification d’accessibilité ni une couverture de tous les appareils. Les captures montrent uniquement le viewport. Aucun aperçu réduit ne peut rendre tous les petits textes d’un écran desktop lisibles sur un téléphone ; les assets web ouvrables séparément permettent le zoom.

## Portfolio

Le dépôt réel est `saadshr/saadshr.github.io`, dossier local `portefolio_maj`. Son état initial comportait une illustration SVG GLCM et une rubrique dépliable, sans les deux anciennes captures annoncées. Deux visuels complémentaires sont donc intégrés à cette seule rubrique et au lecteur modal existant. L’illustration SVG est conservée dans les sources mais masquée pour cette carte. Les autres projets et leurs images restent inchangés.

Livrables : [captures](screenshots/10_research_lab/README.md), [mockups](mockups/10_research_lab/README.md), manifeste des huit captures dans `docs/screenshots/10_research_lab/manifest.json`.
