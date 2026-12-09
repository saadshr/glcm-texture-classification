# Mockups du laboratoire GLCM

- `vue_generale.png` : véritable capture de l’accueil.
- `analyse_glcm.png` : véritable capture de l’analyse matricielle synthétique.

Compositions PNG **4480 × 2520**. Les captures sources mesurent **3840 × 2160** et sont conservées dans `docs/screenshots/10_research_lab/`. Le cadre neutre est ajouté autour de la capture ; les pixels intérieurs restent identiques, à l’échelle **1**, vérification enregistrée dans chaque fichier JSON. Seule l’ombre du cadre est floutée.

Production avec le workflow personnel existant `high-resolution-showcase/scripts/frame.py`, sans dépendance nouvelle :

```powershell
python "$skillRoot/scripts/frame.py" docs/screenshots/10_research_lab/dashboard.png nouveau_dossier/vue_generale.png --size 4480 2520 --style light
python "$skillRoot/scripts/frame.py" docs/screenshots/10_research_lab/glcm.png nouveau_dossier/analyse_glcm.png --size 4480 2520 --style light
```

`$skillRoot` désigne le chemin du skill installé. Choisir un dossier neuf : l’outil refuse l’écrasement. Les versions web du portfolio sont réduites à 1920 × 1080, WebP qualité 92 ; les masters restent ici.
