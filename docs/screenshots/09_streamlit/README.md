# Captures réelles — GLCM Texture Analyzer

Les vingt PNG proviennent de l'application Streamlit exécutée localement, pilotée avec Playwright. Ce ne sont ni des maquettes ni des images simulant un écran historique. Les captures de cette phase illustrent une démonstration actuelle du code et des rapports existants. Les transformations et prédictions de démonstration utilisent une texture synthétique déterministe sans label ; les aperçus DTD utilisent uniquement Train.

## Inventaire

- **01_dashboard.png** : accueil, pipeline, effectifs et référence historique à huit classes.
- **02_dataset_overview.png** : distribution des partitions, trois aperçus `banded` du Train et métadonnées.
- **03_dataset_distribution.png** : même distribution vérifiée, aperçus `dotted` Train et métadonnées Validation. Aucune image Validation ou Test n'est ouverte par cet aperçu.
- **04_rgb_original.png** : import réel de la texture pédagogique, couleurs RGB et histogrammes.
- **05_grayscale_conversion.png** : conversion historique OpenCV, relation approximative et histogramme.
- **06_quantification_16_levels.png** : niveaux 0–15, division entière et histogramme quantifié.
- **07_glcm_0_degrees.png**, **08_glcm_45_degrees.png**, **09_glcm_90_degrees.png**, **10_glcm_135_degrees.png** : comptages orientés pour d=1, décalages effectifs, heatmaps et tables 16 × 16.
- **11_glcm_normalized_matrix.png** : GLCM symétrique normalisée à d=1, 0°, somme unitaire et valeurs complètes.
- **12_six_descriptors.png** : six valeurs calculées, formules et conventions ; vue complète.
- **13_feature_vector_72.png** : détail de la construction du vecteur, graphique d'entropie sur les douze configurations et tableau ordonné de 72 lignes défilables.
- **14_svm_prediction.png** : vraie inférence du SVM huit classes sur la texture synthétique importée, classe prédite et scores OVR non calibrés. Aucune mesure de performance sur cet exemple.
- **15_model_comparison.png** : comparaison historique SVM / forêt sur Validation, avec confusion SVM Validation.
- **16_confusion_matrix_8_classes.png** : confusion Test SVM déjà publiée, lue dans le JSON figé ; aucune nouvelle prédiction Test.
- **17_feature_selection_comparison.png** : expériences A/B/C/D, CV Train et absence de gain confirmé sur Validation.
- **18_four_class_experiment.png** : protocole restreint, comparaison CV Train, métriques et confusion Validation historiques.
- **19_confusion_matrix_4_classes.png** : détail de la confusion quatre classes et de l'avertissement sur les 100/160 prédictions correctes et le seuil non atteint.
- **20_about_limitations.png** : sujet ENSAM, méthodologie, limites mesurées et théoriques, références.

Les captures complètes ont une largeur de 1920 pixels et une hauteur adaptée au contenu. Les détails 13 et 19 sont des fenêtres 1920 × 1080 après défilement réel : le contenu principal visé est intégralement visible, tandis que les sections précédentes et suivantes sortent naturellement de la fenêtre. Les PNG ne sont ni retouchés ni reconstruits. Leur résolution est celle du navigateur ; une métadonnée DPI artificielle n'est pas ajoutée. Les figures scientifiques historiques à 300 dpi restent disponibles dans leurs dossiers.

Le [manifeste](manifest_captures.json) donne les dimensions réelles, les empreintes et la provenance. Les aperçus Train sont destinés à la présentation du mini-projet de recherche ; consulter les conditions du [dataset DTD officiel](https://www.robots.ox.ac.uk/~vgg/data/dtd/) avant tout autre usage.

## Régénération reproductible

1. Lancer `python -m streamlit run app.py` depuis la racine, avec les dépendances de `requirements-app.txt`.
2. Préparer une texture pédagogique dans un **nouveau répertoire local ignoré** : appeler `streamlit_app.services.image_service.synthetic_png()` et écrire les octets sous `texture_pedagogique.png`. Pour vérifier le rejet d'import, créer un `invalide.png` contenant du texte, pas une image. Aucune image Test n'est nécessaire.
3. Créer un nouveau dossier de sortie et utiliser une session Playwright disponible. Aucun navigateur ni paquet n'est installé automatiquement par le script.
4. Charger l'expression de fonction contenue dans [scripts/capture_streamlit.js](../../../scripts/capture_streamlit.js) dans le client Playwright. L'appeler successivement avec le même objet `page` et `group: 1`, puis `2`, `3`, `4`. Passer les options `output`, `uploadPath` et `invalidUploadPath` avec les chemins accessibles au navigateur local. Le dossier de sortie doit exister. Le groupe 1 initialise l'import conservé en session.
5. Vérifier visuellement les PNG et recalculer leurs dimensions et SHA-256. Ne pas écraser les captures versionnées pour une simple reproduction.

Exemple de contrat d'appel dans un client disposant déjà de Playwright et de l'objet `page` :

```javascript
// capture est l'expression de fonction lue depuis scripts/capture_streamlit.js.
await capture(page, {
  group: 1,
  output: "data/generated/09_streamlit/reproduction",
  uploadPath: "data/generated/09_streamlit/texture_pedagogique.png",
  invalidUploadPath: "data/generated/09_streamlit/invalide.png"
});
// Même session : group 2, puis 3, puis 4 avec le même dossier output.
```

Le parcours utilise les liens de navigation de l'application, attend la fin des calculs et des images, vérifie l'absence d'exception Streamlit, exerce les deux vrais SVM sur la texture sans label et contrôle l'absence de débordement horizontal à 1024 × 1366. Les modèles historiques et les trois images Train d'aperçu doivent être présents pour reproduire exactement toutes les captures ; sinon l'application signale leur absence. Le script de capture n'entraîne aucun modèle.

Les barres de décision ne constituent pas des probabilités. Les résultats Test affichés sont exclusivement ceux des rapports historiques. Aucun screenshot n'est présenté comme une nouvelle expérience ou une preuve d'amélioration à quatre classes.
