# Présentation finale ENSAM — classification des textures par GLCM

Support commun de **Saad Sahraoui et Hassna Aitiaz**, encadrés par **Pr. Hammouch**,
ENSAM Rabat, filière INDIA, année universitaire **2026–2027**.
Présentation le **jeudi 3 décembre 2026**. Aucun horaire n'est supposé.

## PDF final fourni

[Présentation finale fournie par les étudiants](presentation_glcm_finale_fournie.pdf)
— **19 pages**, ajoutée le 3 décembre 2026. Copie binaire conforme au fichier
`Black and Blue Futuristic Modern Technology Pitch Deck Presentation.pdf`.

## Livraisons

- [PowerPoint éditable](presentation_glcm_ensam_finale.pptx) : **18 diapositives**, format 16:9.
- [PDF exporté par Microsoft PowerPoint](presentation_glcm_ensam_finale.pdf) : **18 pages**.
- [Notes orales](notes/total.md), également intégrées à chacune des 18 diapositives.
- [Aperçus réels PowerPoint](apercus/) : 2560 × 1440 pixels et trois planches-contact.
- [Contrôle qualité](controle_qualite.md) et [vérifications automatiques](validation/livraison.json).

La cible est **environ 14 minutes**. La durée réelle dépend de l'élocution et
doit être vérifiée par une répétition. Les diapositives 5 à 13 portent l'essentiel
de l'explication technique ; les détails statistiques sont dans les notes.

## Structure des 18 diapositives

1. Classification d’images numériques par GLCM — page de garde.
2. Contexte et problématique.
3. Objectifs et démarche.
4. Le dataset DTD : huit classes de textures.
5. Pipeline de prétraitement.
6. Conversion RGB vers niveaux de gris.
7. Quantification à 16 niveaux.
8. Principe de la matrice de cooccurrence.
9. Calcul de la GLCM : exemple et code.
10. Directions et distances.
11. Symétrisation et normalisation.
12. Extraction des six descripteurs.
13. Un vecteur final de 72 caractéristiques.
14. Classification et protocole expérimental.
15. Résultats principaux à huit classes.
16. Expérience complémentaire à quatre classes.
17. Application Streamlit.
18. Limites, conclusion et perspectives.

## Ouvrir et modifier

Ouvrir le `.pptx` dans Microsoft PowerPoint. Le document contient du texte,
des formes, des matrices composées de cellules éditables, **un graphique natif
avec son classeur de données**, et **neuf équations Office Math**. Il n'est pas
aplati en images de diapositives. Les photographies et la capture Streamlit
restent des images ; elles ne sont pas des éléments d'interface reconstruits.

Le mode de production PPT Master est `flat` : les éléments de contenu sont
locaux aux diapositives. Il ne s'agit pas d'un template institutionnel avec
une bibliothèque complète de dispositions. Les polices utilisées sont Arial,
Consolas pour le code et Cambria Math pour les équations. Un autre logiciel
ou une substitution de police peut modifier leur rendu ; le PDF conserve
la version visuelle contrôlée.

Les notes apparaissent dans le volet **Notes** ou en mode **Présentateur**.
Pour une modification durable, ajuster les sources SVG ou le constructeur
Python, puis régénérer. Les modifications manuelles du PPTX ne sont pas
réimportées automatiquement dans les sources.

## Sources scientifiques et visuelles

Les rapports et le code existants sont les seules sources scientifiques.
`sources_verifiees.json` conserve les données déjà publiées, les noms des
72 colonnes et la provenance SHA-256 des ressources.

- Quatre exemples **Train** DTD : banded, chequered, knitted et cracked.
  Les PNG sont des aperçus dérivés proportionnels, pas des copies du dataset.
  L'image knitted sans motif de marque sert aussi au gris et à la quantification.
  Aucune image officielle n'est modifiée ; aucun exemple Test n'est ouvert.
- Exemple synthétique **4 × 4** : [audit existant](../audit_final/exemple_4x4.json).
  Les matrices montrent explicitement le bloc actif 0–3 de la matrice 16 × 16.
- Matrices de confusion : valeurs des JSON historiques de
  [phase 06](../results/06_classification/test_final.json) et
  [phase 08](../results/08_four_class/validation.json).
  Leur mise en page est nouvelle ; aucune prédiction ni métrique n'est recalculée.
- Capture réelle : [tableau de bord Streamlit historique](../screenshots/09_streamlit/01_dashboard.png).
- Logo ENSAM : copie de celui déjà présent dans `rapport/logos/`.
- Figures d'audit et rapport : consultés pour la cohérence. Les schémas sont
  redessinés en formes éditables plutôt qu'insérés comme diapositives rasterisées.
- Aucun visuel web ni image générée par IA n'est utilisé.

Le DTD provient de l'équipe Oxford VGG ; ses images et leurs éventuelles
marques restent régies par les conditions de leur source. Les exemples servent
ici à l'illustration académique du mini-projet, pas à distribuer le dataset.

## Interprétation obligatoire des résultats

Le **Test historique à huit classes** reste la référence : accuracy **53,50 %**,
F1 macro **52,91 %**, **168/314** prédictions correctes.

L'expérience restreinte knitted/cracked/striped/fibrous obtient **62,50 %**
d'accuracy et **62,86 %** de F1 macro sur **160 Validation**, soit **100/160**.
Elle n'est pas directement comparable au Test à huit classes. Validation a déjà
servi au développement ; le seuil exploratoire de **70 % n'est pas atteint**.
Les perspectives ne sont pas des expériences réalisées. Les effets de la perte
de couleur et de la quantification sur les erreurs n'ont pas été isolés par ablation.

## Reproduction

Les deux skills personnels sont `$slides` pour l'architecture et la revue,
`$ppt-master` **6.10.1**, commit `36da87803977e55bb6ea5de6ec1deab18f4656c2`,
pour l'export natif. Aucun nouveau paquet n'a été installé pour cette livraison.
Pillow et les dépendances du projet doivent être disponibles. Les chemins du
skill sont à adapter si le compte Windows diffère.

Depuis la racine du dépôt, préparer les aperçus **Train** et les sources :

```powershell
.\.venv\Scripts\python.exe docs/presentation_final/preparer_sources.py
python -X utf8 docs/presentation_final/construire_diaporama.py --plan
python -X utf8 docs/presentation_final/construire_diaporama.py
$skillDir = Join-Path $env:USERPROFILE '.codex\skills\ppt-master'
$deckDir = (Resolve-Path 'docs/presentation_final').Path
python -X utf8 "$skillDir/scripts/stamp_native_fallbacks.py" "$deckDir/svg_output" --write
python -X utf8 "$skillDir/scripts/svg_quality_checker.py" "$deckDir" --canonical-authoring --stage final --json
```

Arrêter si le contrôle retourne une erreur. Après contrôle, générer les notes
et l'export, une commande à la fois :

```powershell
python -X utf8 docs/presentation_final/construire_diaporama.py --notes
python -X utf8 "$skillDir/scripts/total_md_split.py" "$deckDir"
python -X utf8 "$skillDir/scripts/finalize_svg.py" "$deckDir"
python -X utf8 "$skillDir/scripts/svg_to_pptx.py" "$deckDir" --native-charts-and-tables --no-animations
```

Le convertisseur produit un fichier horodaté dans `exports/`. Après avoir
préservé toute modification manuelle de la livraison, copier l'export retenu
sous `presentation_glcm_ensam_finale.pptx`. Pour les rendus et le PDF,
**Microsoft PowerPoint installé sous Windows** est nécessaire :

```powershell
& docs/presentation_final/exporter_powerpoint.ps1
python -X utf8 docs/presentation_final/verifier_livraison.py
```

`pdfinfo` de Poppler doit être disponible dans le PATH pour ce dernier contrôle.
Le script d'export ouvre uniquement ce deck, en lecture seule et sans fenêtre,
et n'enregistre pas le PPTX. Les aperçus et le PDF sont régénérés ; sauvegarder
les versions modifiées manuellement avant de relancer la chaîne.

Aucun de ces scripts ne lance `fit`, `predict`, une nouvelle sélection de
variables ou une évaluation ML. La suite historique ouvrant un exemple Test
n'est pas nécessaire à cette production documentaire et n'est pas relancée.

Les intermédiaires `exports/`, `backup/`, `svg_final/`, le serveur d'aperçu et
les caches sont ignorés par Git. Les sources et livraisons finales sont suivies.
