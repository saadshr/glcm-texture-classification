# Captures réelles — Scientific Research Lab

Captures Playwright du 9 décembre 2026 : viewport **1920 × 1080**, DPR **2**, PNG natifs **3840 × 2160**. Aucun agrandissement artificiel. Les captures couvrent le viewport ; elles ne constituent pas des captures intégrales des pages défilantes.

- `dashboard.png` : accueil, protocole et indicateurs historiques.
- `dataset.png` : métadonnées et aperçus contrôlés de Train.
- `traitement.png` : comparaison RGB, niveaux de gris et quantification.
- `glcm.png` : exemple synthétique et GLCM normalisée, distance 1, angle 0°.
- `caracteristiques.png` : six descripteurs réellement implémentés.
- `classification.png` : espace de démonstration avant toute prédiction.
- `evaluation.png` : lecture des résultats historiques, sans nouvelle évaluation.
- `methodologie.png` : constats mesurés, propriétés et hypothèses.

Les transformations illustrées utilisent l’exemple synthétique déterministe de l’application. Seule la page Dataset affiche les trois aperçus Train déjà autorisés. Aucune image Test n’est ouverte. La matrice historique affichée dans Résultats est lue depuis les rapports existants.

## Régénérer

Lancer `.venv/Scripts/python.exe -m streamlit run app.py`, puis utiliser un navigateur Playwright déjà installé. Le module `scripts/capture_research_lab.cjs` exporte une fonction :

```javascript
await require('./scripts/capture_research_lab.cjs')(browser, {
  baseURL: 'http://127.0.0.1:8501/', outputDir: 'nouveau_dossier_de_captures'
});
```

La fonction attend les polices, images et composants ; elle refuse les fichiers existants, exceptions et squelettes de chargement. Inspecter ensuite les captures. `python scripts/manifest_research_lab.py` vérifie les huit fichiers de cette collection et recalcule `manifest.json` (dimensions et SHA-256).
