# Structure recommandée du futur rapport d'ingénieur

Ce document est un **plan préparatoire**, pas le rapport universitaire. Il ne fixe aucune règle ENSAM. L'ordre, la pagination et les rubriques administratives seront adaptés après lecture du modèle officiel lors de la prochaine phase.

## Éléments préliminaires à confirmer

Page de garde, noms des étudiants, filière, encadrant, année, date et éventuelles déclarations : informations manquantes. Résumé, sommaire et listes de figures seront rédigés après validation du contenu et du modèle. Ne pas inventer de signatures, contributions ou exigences de mise en page.

## 1. Introduction et contexte

Présenter le sujet exact : « Classification d'images numériques en utilisant les matrices de cooccurrence ». Situer les textures d'images et la motivation universitaire. Ne pas présenter DTD comme un dataset de sols ou d'identification physique de matériaux. Figure candidate : [architecture générale](rapport/01_architecture_generale.png).

## 2. Problématique, objectifs et périmètre

Expliquer ce que le projet cherche à distinguer, ce qui est effectivement implémenté et les limites de généralisation. Distinguer démonstration qualitative et évaluation quantitative. Source : README et audit scientifique.

## 3. Dataset et qualité des données

Décrire source DTD, huit classes et split 1. Séparer audit officiel 960 chemins/16 paires et expérience dérivée 944 contenus/315–315–314. Documenter SHA-256, quasi-doublons non étudiés, annotations préservées et conditions d'utilisation. Illustration : [distribution](rapport/02_distribution_dataset.png). Sources : manifestes et rapports dataset.

## 4. Fondements théoriques et prétraitement

Définir cooccurrence et niveaux de gris. Expliquer OpenCV BGR, RGB d'affichage, conversion et quantification déterministe. Utiliser les figures [RGB](rapport/03_image_originale_rgb.png), [gris](rapport/04_conversion_niveaux_gris.png) et [quantification](rapport/05_quantification_16_niveaux.png), clairement légendées comme synthétiques.

## 5. Construction des matrices GLCM

Suivre l'exemple 4 × 4 avant de généraliser : paires orientées, limites aux bords, C, C+Cᵀ puis normalisation. Expliquer 16 × 16 et tenseur `(16,16,3,4)`, arrondis et doublons géométriques. Figures [06](rapport/06_comptage_paires_pixels.png) à [10](rapport/10_comparaison_directions.png). Conserver le JSON de calcul comme annexe technique si pertinent.

## 6. Extraction de caractéristiques

Présenter les six formules et conventions, leur interprétation et la signature de 72 entrées. Ne pas confondre ASM/Energy ou variance marginale/variance des cases. Figures [six descripteurs](rapport/11_six_descripteurs.png) et [vecteur](rapport/12_vecteur_72_caracteristiques.png). L'ordre complet figure dans le CSV dédié.

## 7. Méthodologie Machine Learning et protocoles

Définir rôle de Train/Validation/Test, scaler et Pipeline, candidats SVM/forêt et sélection phase 06. Présenter ensuite CV Train phase 07 et sélection imbriquée D, puis expérience restreinte phase 08. Expliquer qu'il n'y a pas de CV phase 06, ni ajustement Train+Validation. Figure : [architecture de classification](rapport/13_architecture_classification.png).

## 8. Résultats expérimentaux

Conserver trois sous-sections distinctes : référence huit classes, sélection de caractéristiques et quatre classes. Utiliser les chiffres publiés, le [tableau CSV](comparaison_resultats_historiques.csv) et les figures [14](rapport/14_comparaison_modeles.png) à [18](rapport/18_matrice_confusion_quatre_classes.png). Ne pas refaire les expériences pour compléter ce chapitre. La confusion Test est historique ; aucun accès aux images Test.

## 9. Analyse et discussion

Commenter les confusions, la compacité sans gain Validation, la restriction des classes et le seuil non atteint. Séparer faits mesurés, propriétés mathématiques, explications plausibles et hypothèses. Ne pas attribuer quantitativement les erreurs à la perte de couleur ou à la quantification sans ablation.

## 10. Application Streamlit

Présenter huit pages, services, traitement en mémoire et intégrité de l'inférence. Indiquer artefacts nécessaires, scores non probabilistes, limites de la forêt et problème de traduction non intégré à la base. Figure : [interface réelle](rapport/19_interface_streamlit.png). La prédiction d'un import n'est pas une nouvelle mesure d'accuracy.

## 11. Limites, perspectives et conclusion

Rappeler petits effectifs, séparation unique, quasi-doublons, limites globales et directionnelles, Validation réutilisée et conditions de portabilité. Les perspectives restent des propositions, sans nouvelle expérience ni promesse de gain. La conclusion devra répondre au sujet et au cahier des charges réellement fourni.

## Références et annexes possibles

Références officielles DTD et bibliothèques, citations à vérifier avec le style imposé. Annexes possibles : ordre des 72 colonnes, exemple 4 × 4, commandes de reproduction, tests et provenance des figures. Les tableaux de prédictions, données brutes et pickles ne doivent pas être ajoutés automatiquement au document ni au dépôt.
