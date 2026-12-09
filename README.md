# Classification de textures par GLCM

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-2.4-013243?logo=numpy)
![OpenCV](https://img.shields.io/badge/OpenCV-5.0-5C3EE8?logo=opencv)
![scikit-image](https://img.shields.io/badge/scikit--image-0.26-65A5A6)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.8-F7931E?logo=scikitlearn&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.10-11557C)
![Streamlit](https://img.shields.io/badge/Streamlit-1.57-FF4B4B?logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-3.1-150458?logo=pandas&logoColor=white)

GLCM Texture Classification est un mini-projet universitaire Python consacré à la classification de textures par matrices de cooccurrence des niveaux de gris (Gray-Level Co-occurrence Matrix, GLCM). **Le prétraitement, les GLCM, les six descripteurs et la comparaison SVM / forêt aléatoire sont implémentés et testés.** Les 944 images du manifeste expérimental disposent de 72 caractéristiques chacune. La phase 06 d’apprentissage automatique supervisé (Supervised Machine Learning) est réalisée. La phase 07 compare quatre stratégies de sélection ; sa réduction à 60 caractéristiques améliore la CV Train, mais ne confirme pas de gain sur Validation. **GLCM Texture Analyzer**, l’application Streamlit de phase 09, permet désormais d’explorer et de démontrer la chaîne existante.

![GLCM Texture Analyzer — laboratoire scientifique](docs/screenshots/10_research_lab/dashboard.png)

## Application interactive — phase 09

**Analyse et classification intelligente des textures par matrices de cooccurrence.** Huit pages en français : tableau de bord, dataset, prétraitement, matrices GLCM, caractéristiques, classification, résultats historiques, méthodologie et limites. L’identité **Scientific Research Lab** associe ivoire, graphite, violet et ambre, avec une navigation organisée en Collection, Analyse et Interprétation. Le laboratoire d’image reste distinct des résultats expérimentaux archivés.

La [refonte visuelle](docs/research_lab_redesign.md) conserve les algorithmes, les six descripteurs, les 72 caractéristiques et les modèles historiques. Consulter les [huit captures natives 4K](docs/screenshots/10_research_lab/README.md) et les [deux mockups sans agrandissement artificiel](docs/mockups/10_research_lab/README.md). Les captures de phase 09 ci-dessous sont conservées comme illustrations historiques.

### Galerie de l’application Streamlit

Captures réelles de l’interface **Scientific Research Lab**, en 3840 × 2160 pixels natifs. Le tableau de bord est présenté en tête du README ; les vues suivantes illustrent le parcours d’analyse. Les transformations sont montrées sur l’exemple synthétique déterministe, sans nouvelle expérience ni réévaluation Test.

**Prétraitement — de l’image RGB aux 16 niveaux de gris**

![Comparaison de l’image RGB, de sa conversion en niveaux de gris et de sa quantification à 16 niveaux](docs/screenshots/10_research_lab/traitement.png)

**Matrices GLCM — configuration spatiale et heatmap normalisée**

![Laboratoire GLCM avec image quantifiée, distance, orientation et matrice normalisée](docs/screenshots/10_research_lab/glcm.png)

**Caractéristiques — six descripteurs, formules et valeurs calculées**

![ASM, contraste, corrélation, variance, IDM et entropie calculés sur l’exemple synthétique](docs/screenshots/10_research_lab/caracteristiques.png)

**Résultats — consultation des métriques et matrices de confusion historiques**

![Évaluation historique à huit classes, métriques SVM et matrice de confusion archivées](docs/screenshots/10_research_lab/evaluation.png)

<details>
<summary>Voir aussi : dataset, classification et limites scientifiques</summary>

**Dataset — métadonnées et aperçus contrôlés de Train**

![Exploration du dataset DTD et aperçus limités aux images Train](docs/screenshots/10_research_lab/dataset.png)

**Classification — espace d’inférence avant le lancement d’une prédiction**

![Interface de classification avec sélection du protocole historique et déclenchement explicite de l’inférence](docs/screenshots/10_research_lab/classification.png)

**Méthodologie — constats mesurés, propriétés et hypothèses**

![Présentation des limites scientifiques, des observations mesurées et des pistes non expérimentées](docs/screenshots/10_research_lab/methodologie.png)

</details>

### Installation et lancement

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
& .\.venv\Scripts\python.exe -m streamlit run app.py
```

L’application démarre sur [127.0.0.1:8501](http://127.0.0.1:8501). L’import JPG/PNG est limité à 8 Mio et 4 millions de pixels. Sans import, une texture synthétique déterministe sans label illustre les calculs. Les 72 colonnes gardent l’ordre historique.

Les vrais SVM à huit et quatre classes sont utilisables **si leurs artefacts locaux de confiance sont présents**, après contrôle d’empreinte et de compatibilité. Un clone sans modèles affiche une inférence indisponible ; aucun modèle n’est entraîné automatiquement. Les rapports restent consultables sans le CSV de caractéristiques. Les images DTD et les modèles restent ignorés par Git. Les aperçus du dataset utilisent seulement Train ; un import identique à une image Test connue est bloqué avant décodage.

![Quantification interactive à 16 niveaux](docs/screenshots/09_streamlit/06_quantification_16_levels.png)

![Prédiction réelle du SVM historique sur une texture synthétique sans label](docs/screenshots/09_streamlit/14_svm_prediction.png)

Cette prédiction est qualitative, sans vérité terrain ni nouvelle mesure d’accuracy. Les scores de décision OVR ne sont pas des probabilités calibrées. La forêt dispose de rapports historiques mais pas d’artefact d’inférence sauvegardé. **Aucune expérience, aucun entraînement et aucune réévaluation Test ne sont lancés par l’application.**

Consulter l’[audit](docs/phase09_streamlit_audit.md), le [guide d’architecture et de lancement](docs/phase09_streamlit.md) et les [vingt captures réelles avec leur procédure de régénération](docs/screenshots/09_streamlit/README.md). Les résultats scientifiques initiaux ci-dessous restent les références.

Le sous-ensemble DTD expérimental préparé contient 944 images uniques selon SHA-256, réparties en 315 images d’entraînement, 315 de validation et 314 de test. L’audit officiel conserve les 960 chemins initiaux et documente les 16 paires dupliquées, dont 8 inter-partitions. Les images et annotations officielles restent intactes. La garantie concerne les doublons exacts, pas les quasi-doublons. Consulter le [rapport de nettoyage](docs/data_cleaning_report.md) et le [répertoire de données](data/README.md). Le modèle sélectionné uniquement sur Validation est un SVM RBF : son évaluation finale unique sur Test donne **53,50 % d’exactitude** et **52,91 % de F1 macro**. Le [rapport de phase 06](docs/phase06_results.md) précise le protocole et ses limites.

## Problématique et motivation

Les matériaux peuvent différer par la rugosité, la régularité, la granularité et la structure directionnelle de leur surface. Ces propriétés visuelles peuvent être difficiles à représenter à partir des seules intensités des pixels ou de statistiques globales d’intensité.

Les descripteurs GLCM résument les relations spatiales entre niveaux de gris voisins. L’expérience étudie si ces statistiques de texture interprétables permettent de distinguer des catégories de matériaux selon un protocole expérimental reproductible. Les difficultés possibles comprennent les variations d’éclairage, l’échelle des images, l’orientation des surfaces et la variabilité au sein de chaque catégorie de matériaux.

## Objectifs du projet

Les objectifs du projet sont les suivants ; leur état réel est précisé dans la feuille de route :

- Définir une chaîne reproductible de prétraitement et d’extraction de caractéristiques de texture.
- Calculer les GLCM pour plusieurs distances et orientations.
- Extraire les six descripteurs de texture de Haralick spécifiés.
- Entraîner et comparer des modèles de classification supervisée de référence pour les textures de matériaux.
- Évaluer les performances prédictives sur des données réservées à l’évaluation (Held-Out Data), à l’aide de métriques par classe.
- Étudier l’influence de la quantification et de la configuration GLCM sur les performances.
- Proposer une interface Streamlit pour examiner les images, les caractéristiques et les prédictions après validation de la chaîne de traitement principale.

Le prétraitement, la quantification, les GLCM et l’extraction des caractéristiques (Feature Extraction) sont réalisés. Les deux modèles de référence et leurs métriques sont également réalisés. L’interface Streamlit est implémentée ; les résultats mesurés restent limités au protocole DTD documenté.

## Fondements scientifiques : matrice de cooccurrence des niveaux de gris

Une matrice de cooccurrence des niveaux de gris compte la fréquence d’apparition de paires de niveaux de gris à un décalage spatial donné dans une image. Pour une image en niveaux de gris quantifiée sur `L` niveaux, la GLCM est de dimension `L x L`. L’entrée `C(i, j; d, theta)` compte les paires de pixels valides dont le pixel de référence a le niveau `i` et dont le voisin, à la distance `d` et à l’orientation `theta`, a le niveau `j`.

La normalisation des effectifs fournit une distribution de probabilité conjointe :

```text
P(i, j) = C(i, j) / sum_i sum_j C(i, j)
```

La somme des coefficients de chaque matrice normalisée non vide vaut un. Des décalages différents décrivent des relations spatiales différentes ; la caractérisation d’une texture nécessite donc généralement plusieurs GLCM.

L’implémentation actuelle utilise 16 niveaux, une symétrisation et une normalisation par matrice. La quantification réduit la taille des matrices et peut influer sur la sensibilité aux textures. Les conventions de décalage et les limites aux bords sont détaillées ci-dessous ; la comparaison expérimentale de configurations n’est pas encore réalisée.

## Installation et environnement

Environnement vérifié sous Windows : Python 3.12.1, NumPy 2.4.3, OpenCV 5.0.0.93, scikit-image 0.26.0, Matplotlib 3.10.8, scikit-learn 1.8.0, Pillow 12.1.1, Streamlit 1.57.0, Pandas 3.1.1 et pytest 9.2.0. Les dépendances scientifiques sont spécifiées dans [requirements.txt](requirements.txt), l’interface dans [requirements-app.txt](requirements-app.txt) et les tests dans [requirements-dev.txt](requirements-dev.txt). Pillow valide notamment les imports ; scikit-learn fournit les pipelines historiques, sans ajustement dans l’application.

Depuis la racine du dépôt, pour un nouvel environnement :

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
& .\.venv\Scripts\python.exe -m pytest -q --deselect 'tests/test_feature_extraction.py::test_two_real_images_per_partition_are_finite_reproducible_and_unchanged[test]'
```

Dans l’environnement local utilisé pour cette phase, les bibliothèques déjà présentes sont réutilisées par un environnement créé avec `--system-site-packages`. Les installations des phases précédentes sont réutilisées. Aucun paquet n’a été installé pendant la phase 06 ; scikit-learn était déjà disponible et sa version est désormais déclarée. Les versions ci-dessus décrivent l’environnement testé ; les dépendances transitives ne constituent pas un verrouillage complet de l’environnement.

## Architecture minimale et fonctions implémentées

```text
app.py                  # lancement de l’application Streamlit
streamlit_app/
  services/             # images, métadonnées et inférence authentifiée
  views/                # huit pages pédagogiques et résultats historiques
  charts.py             # graphiques Matplotlib
  ui.py                 # composants partagés et état de session
  styles/theme.css      # thème bleu nuit et blanc
.streamlit/config.toml  # thème natif et limites d’import
glcm_texture/
  __init__.py
  preprocessing.py      # lecture, conversion et quantification
  glcm.py               # appel validé à graycomatrix
  features.py           # six descripteurs NumPy et ordre fixe des 72 colonnes
  classification.py     # audit, pipelines Train, sélection Validation, Test unique
  feature_selection.py  # variantes dérivées ; extraction originale préservée
  four_class.py         # classement Train OOF et expérience complémentaire
  reporting.py          # figures depuis les rapports figés, sans entraînement
  visualization.py      # figure Matplotlib à quatre panneaux
examples/
  glcm_demo.py          # exemple synthétique 4x4 exécutable
tests/
  test_image_processing.py
  test_create_leakage_free_splits.py
  test_features.py
  test_feature_extraction.py
  test_classification.py
  test_reporting.py
  test_feature_selection.py
  test_four_class.py
scripts/
  prepare_dtd.py
  create_leakage_free_splits.py
  extract_features.py   # export local, sans modification du manifeste
  classify_textures.py  # étapes validation puis test, sorties exclusives
  generate_figures.py   # export reproductible à 300 dpi
  experiment_feature_selection.py  # CV Train, puis contrôle Validation
  plot_feature_selection.py        # cinq figures depuis les rapports figés
  experiment_four_class.py         # sélection Train, puis Validation unique
  plot_four_class.py               # six figures complémentaires
data/metadata/         # manifestes et audits, inchangés
data/processed/        # CSV de caractéristiques local, ignoré par Git
data/models/           # modèle et marqueur Test locaux, ignorés par Git
docs/results/06_classification/  # métriques JSON versionnées
docs/screenshots/      # figures PNG et inventaire de provenance
```

- `load_image(path)` décode une image en BGR `uint8` avec OpenCV. Python lit les octets et `cv2.imdecode` réalise le décodage, afin de prendre en charge les chemins accentués sous Windows. Le fichier source n’est jamais réécrit. `IMREAD_COLOR` demande trois canaux sur 8 bits ; les éventuels canaux alpha sont ignorés et les fichiers en niveaux de gris sont décodés sur trois canaux. `IMREAD_IGNORE_ORIENTATION` évite une rotation EXIF automatique et préserve les dimensions natives utilisées dans le manifeste.
- `to_grayscale(image, color_order="BGR")` utilise `cv2.cvtColor`. Une entrée RGB exige explicitement `color_order="RGB"`. Une entrée déjà en niveaux de gris est copiée.
- `quantize_grayscale(gray)` calcule `gray // 16` : 0–15 donnent 0, 16–31 donnent 1, et 240–255 donnent 15. Les intervalles sont fixes ; il n’y a ni ajustement à l’image ni apprentissage d’une échelle.
- `compute_glcm(quantized, symmetric=True, normed=True)` renvoie les 12 matrices sous la forme `(16, 16, 3, 4)`.
- `plot_preprocessing(image_bgr)` renvoie une figure affichant l’original en RGB, les niveaux de gris, la quantification et une GLCM. `distance_index` et `angle_index` permettent de sélectionner la matrice représentée. L’appelant choisit de montrer ou de sauvegarder la figure.
- `asm(P)`, `contrast(P)`, `correlation(P)`, `variance(P)`, `idm(P)` et `entropy(P)` calculent les six descripteurs d’une matrice de probabilité ; `texture_features(P)` les renvoie ensemble dans cet ordre.
- `extract_glcm_features(matrices)` transforme les 12 GLCM en un tableau `(3, 4, 6)`. `flatten_glcm_features(matrices)` fournit le vecteur `(72,)` associé à `FEATURE_COLUMNS`.

Les tableaux doivent être non vides et de type `uint8`. Les conversions en niveaux de gris acceptent deux dimensions ou trois canaux couleur ; les tableaux flottants, valeurs hors du domaine représentable, canaux ambigus et formes invalides sont rejetés sans remise à l’échelle implicite. Les GLCM exigent une entrée 2D dont les valeurs sont comprises entre 0 et 15 et une taille minimale de 4×4, afin que les 12 configurations disposent toutes de paires valides. Un fichier absent provoque `FileNotFoundError` ; un fichier vide ou indécodable provoque `ValueError`. Aucun redimensionnement, déplacement ou écrasement d’image n’est effectué.

## Exemple explicite : couleur, niveaux de gris et GLCM

Les appels suivants s’exécutent depuis la racine du dépôt avec l’interpréteur de l’environnement virtuel. Le chemin présenté existe dans le manifeste expérimental ; il suppose le dataset déjà préparé localement.

```python
import cv2
import numpy as np
from skimage.feature import graycomatrix
from glcm_texture import load_image, quantize_grayscale, compute_glcm

bgr = load_image("data/raw/dtd/images/banded/banded_0005.jpg")
gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
quantized = quantize_grayscale(gray)  # uint8, valeurs 0 à 15

# Appel scikit-image explicite, équivalent aux paramètres du module.
matrices = graycomatrix(
    quantized,
    distances=[1, 2, 3],
    angles=[0, np.pi / 4, np.pi / 2, 3 * np.pi / 4],
    levels=16,
    symmetric=True,
    normed=True,
)
validated_matrices = compute_glcm(quantized)
assert matrices.shape == (16, 16, 3, 4)
np.testing.assert_array_equal(matrices, validated_matrices)
np.testing.assert_allclose(matrices.sum(axis=(0, 1)), 1.0)

# BGR → RGB uniquement pour l’affichage couleur avec Matplotlib.
rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
# Pour une entrée RGB, utiliser cv2.COLOR_RGB2GRAY et non COLOR_BGR2GRAY.
```

Une matrice est de taille **16×16** parce que le pixel de référence et son voisin peuvent chacun prendre 16 niveaux quantifiés ; cette taille ne dépend pas des dimensions spatiales de l’image. Les deux derniers axes indexent les trois distances puis les quatre orientations. Une GLCM normalisée est de type `float64` ; les effectifs non normalisés renvoyés par scikit-image sont de type `uint32`.

## Décalages, symétrie et normalisation

Dans le tableau image, les lignes croissent vers le bas et les colonnes vers la droite. Pour ces angles, scikit-image arrondit `d * sin(theta)` et `d * cos(theta)` en décalages entiers `(delta_ligne, delta_colonne)`. Dans l’ordre 0°, 45°, 90°, 135° :

- Distance 1 : `(0, 1)`, `(1, 1)`, `(1, 0)`, `(1, -1)`.
- Distance 2 : `(0, 2)`, `(1, 1)`, `(2, 0)`, `(1, -1)`.
- Distance 3 : `(0, 3)`, `(2, 2)`, `(3, 0)`, `(2, -2)`.

Ainsi, 45° désigne ici un voisin vers le bas et la droite ; 135° vers le bas et la gauche. Les paires sortant de l’image sont ignorées, sans remplissage ni retour circulaire. La distance nominale n’est pas toujours la distance euclidienne effective : les diagonales de distances 1 et 2 utilisent ici le même décalage après arrondi. Ces conventions sont vérifiées par un comptage indépendant dans les tests.

Avec `symmetric=False`, `C(i, j)` compte les paires orientées du niveau `i` vers le niveau `j`. Avec `symmetric=True`, scikit-image calcule **`C + C.T`** : les deux ordres sont réunis et les effectifs diagonaux sont également doublés. Avec `normed=True`, chacune des 12 matrices est divisée par sa propre somme après symétrisation. Chaque matrice somme donc à 1 ; l’ensemble des 12 matrices n’est pas une unique distribution sommant à 1. Le minimum de 4×4 évite les configurations sans paire, qui resteraient nulles dans scikit-image.

## Exemple pédagogique synthétique 4×4

```python
import cv2
import numpy as np
from glcm_texture import to_grayscale, quantize_grayscale, compute_glcm

gray_input = np.tile(np.array([0, 0, 16, 16], dtype=np.uint8), (4, 1))
bgr = cv2.cvtColor(gray_input, cv2.COLOR_GRAY2BGR)
gray = to_grayscale(bgr)
quantized = quantize_grayscale(gray)
directed = compute_glcm(quantized, symmetric=False, normed=False)
symmetric = compute_glcm(quantized, symmetric=True, normed=False)
normalized = compute_glcm(quantized)  # symmetric=True, normed=True
print(gray)
print(quantized)
print(directed[:2, :2, 0, 0])
print(symmetric[:2, :2, 0, 0])
print(normalized[:2, :2, 0, 0])
```

Résultats analytiques, également vérifiés par les tests :

```text
Niveaux de gris :           Quantification :
[[ 0  0 16 16]             [[0 0 1 1]
 [ 0  0 16 16]              [0 0 1 1]
 [ 0  0 16 16]              [0 0 1 1]
 [ 0  0 16 16]]             [0 0 1 1]]

Pour d=1 et angle=0 :
C = [[4 4]     C + C.T = [[8 4]     P = [[0.33333333 0.16666667]
     [0 4]]               [4 8]]         [0.16666667 0.33333333]]
Somme : 12                Somme : 24     Somme : 1
```

Chaque ligne contient trois paires horizontales : `(0, 0)`, `(0, 1)` et `(1, 1)`. Sur quatre lignes, chaque paire apparaît quatre fois ; `(1, 0)` n’apparaît pas dans ce sens. La symétrisation ajoute les paires inverses. Seul le bloc des niveaux 0 et 1 est affiché ci-dessus ; les autres entrées de la matrice 16×16 sont nulles. Ces nombres décrivent un exemple construit, pas des performances expérimentales sur DTD.

Pour afficher les intermédiaires et les quatre panneaux Matplotlib :

```powershell
& .\.venv\Scripts\python.exe -m examples.glcm_demo
# Export sans fenêtre ; sortie locale ignorée par Git, jamais écrasée.
$env:MPLBACKEND = "Agg"
& .\.venv\Scripts\python.exe -m examples.glcm_demo --no-show --output data/generated/glcm_demo.png
```

La heatmap utilise `viridis`, une origine en haut à gauche et une interpolation au plus proche voisin. Les échelles des niveaux de gris et quantifiés restent respectivement fixées à 0–255 et 0–15. Les petites images sont annotées numériquement pour rendre les intensités faibles lisibles. Les images officielles ne sont pas modifiées lors de l’affichage ou de l’export d’une figure distincte.

## Tests et vérifications

```powershell
& .\.venv\Scripts\python.exe -m pytest -q --deselect 'tests/test_feature_extraction.py::test_two_real_images_per_partition_are_finite_reproducible_and_unchanged[test]'
# Vérification du dataset existant sans régénération ni écrasement.
& .\.venv\Scripts\python.exe scripts/create_leakage_free_splits.py --verify --seed 42
```

La phase 06 avait validé **180 tests**. La phase 07 a validé 199 tests exécutés ; la suite courante de phase 08 comprend **215 tests exécutés avec succès et un cas désélectionné** : sur instruction explicite de l’utilisateur, le cas d’intégration lisant deux images Test est exclu pendant la phase 07, sans modifier les tests existants. Les vingt cas de phase 07 couvrent les sélecteurs, les groupes de corrélations et la CV imbriquée ; seize cas supplémentaires de phase 08 couvrent le classement des classes, les prédictions hors pli et le contrôle Validation unique. Les lignes Test ne sont pas converties pour ces expériences. Elle couvre les 16 tests initiaux de nettoyage, le prétraitement BGR/RGB, la quantification, les 12 GLCM, les six formules analytiques et l’export reproductible. Les nouveaux tests vérifient les rôles Train/Validation/Test, les pipelines, le scaler ajusté sur Train, l’exclusion des métadonnées, les métriques connues, la reproductibilité et le verrou d’évaluation Test unique. Les tests de classification utilisent des données synthétiques et ne relancent pas l’expérience Test réelle. Les rendus PNG vérifient les dimensions, les empreintes et l’absence d’appel à `fit` ou `predict`. Les tests d’intégration d’extraction sur images réelles sont ignorés lorsque le dataset local est absent. Aucun test ne modifie les données officielles.

Sources techniques : [graycomatrix — scikit-image](https://scikit-image.org/docs/0.26.x/api/skimage.feature.html#skimage.feature.graycomatrix), [conversions de couleur — OpenCV](https://github.com/opencv/opencv/blob/5.x/modules/imgproc/doc/colors.markdown), [imshow — Matplotlib](https://matplotlib.org/3.10.8/api/_as_gen/matplotlib.axes.Axes.imshow.html).

## Caractéristiques de texture de Haralick

L’ensemble de caractéristiques implémenté dans `glcm_texture/features.py` comprend les six descripteurs suivants, calculés uniquement avec NumPy. Dans les définitions ci-dessous, `P(i, j)` est une GLCM normalisée, les indices vont de `0` à `L - 1` et chaque double somme porte sur toutes les entrées `(i, j)`.

```text
px(i) = sum_j P(i, j)              py(j) = sum_i P(i, j)
mu_x = sum_i i * px(i)            mu_y = sum_j j * py(j)
sigma_x^2 = sum_i (i - mu_x)^2 * px(i)
sigma_y^2 = sum_j (j - mu_y)^2 * py(j)
```

### Second moment angulaire (Angular Second Moment, ASM)

```text
ASM = sum_i sum_j P(i, j)^2
```

L’ASM mesure la concentration des probabilités de cooccurrence. Des valeurs plus élevées indiquent une distribution concentrée sur un nombre plus restreint d’entrées. L’énergie vaut la racine carrée de l’ASM : elle ne fait pas partie des six descripteurs exportés et ne remplace pas l’ASM.

### Contraste (Contrast)

```text
Contrast = sum_i sum_j (i - j)^2 * P(i, j)
```

Le contraste mesure les différences de niveaux de gris entre pixels appariés, en attribuant un poids plus élevé aux différences importantes.

### Corrélation (Correlation)

```text
Correlation = sum_i sum_j (i - mu_x) * (j - mu_y) * P(i, j)
              / (sigma_x * sigma_y)
```

La corrélation mesure la dépendance linéaire entre les niveaux de gris appariés. La formule n’est pas définie si l’un des écarts-types marginaux est nul. **Convention retenue : retourner `0.0` si une marge est constante ou si une variance marginale vaut exactement zéro.** Aucun seuil arbitraire ne ramène les petites variances positives à zéro. Les divisions sont effectuées successivement par `sigma_x` et `sigma_y` pour éviter le sous-dépassement numérique qui pourrait résulter du produit de deux variances très petites. Cette convention est documentée et testée ; elle ne constitue pas une mesure de dépendance pour une marge constante.

### Variance

```text
Variance = sum_i sum_j (i - mu_x)^2 * P(i, j)
```

Le projet utilise la variance marginale selon les lignes, qui mesure la dispersion des niveaux de gris autour de `mu_x`. Ce n’est ni la variance des coefficients de la matrice, ni une moyenne des variances des deux marges. Un test sur une matrice non symétrique distingue explicitement la marge des lignes de celle des colonnes.

### Moment inverse des différences (Inverse Difference Moment, IDM)

```text
IDM = sum_i sum_j P(i, j) / (1 + (i - j)^2)
```

L’IDM privilégie les cooccurrences proches de la diagonale principale et décrit la similarité locale des niveaux de gris. Des mesures d’homogénéité apparentées peuvent employer d’autres dénominateurs ; l’implémentation utilise exactement le carré de la différence défini ci-dessus.

### Entropie (Entropy)

```text
Entropy = -sum_i sum_j P(i, j) * log2(P(i, j))
```

L’entropie mesure l’incertitude de la distribution des cooccurrences. Les entrées de probabilité nulle contribuent pour zéro et les logarithmes en base 2 expriment l’entropie en bits.

## Extraction des 72 caractéristiques

Les fonctions rejettent les matrices vides, non carrées, complexes, booléennes, non numériques, négatives ou non finies. Les coefficients doivent appartenir à `[0, 1]` et chaque matrice doit sommer à 1, avec une tolérance absolue de `1e-8` et une tolérance relative nulle. Cette tolérance couvre les arrondis flottants ; aucune renormalisation silencieuse n’est appliquée. L’entropie sélectionne les probabilités strictement positives avant `log2`, ce qui évite `log2(0)`. Les résultats sont en `float64` et doivent tous être finis.

Exemple d’extraction pour une image déjà présente dans le manifeste :

```python
from glcm_texture import (
    FEATURE_COLUMNS, load_image, to_grayscale, quantize_grayscale,
    compute_glcm, extract_glcm_features, flatten_glcm_features,
)

bgr = load_image("data/raw/dtd/images/banded/banded_0005.jpg")
matrices = compute_glcm(quantize_grayscale(to_grayscale(bgr)))
tensor = extract_glcm_features(matrices)
vector = flatten_glcm_features(matrices)
assert tensor.shape == (3, 4, 6)
assert vector.shape == (72,)
assert len(FEATURE_COLUMNS) == 72
print(FEATURE_COLUMNS[:6])
# ('asm_d1_a0', 'contrast_d1_a0', 'correlation_d1_a0',
#  'variance_d1_a0', 'idm_d1_a0', 'entropy_d1_a0')
```

L’ordre est fixe : distances `1, 2, 3`, puis angles `0, 45, 90, 135` degrés, puis descripteurs `asm, contrast, correlation, variance, idm, entropy`. L’aplatissement utilise l’ordre C : l’indice vaut `((distance_index * 4) + angle_index) * 6 + feature_index`. La première colonne est `asm_d1_a0` et la dernière `entropy_d3_a135`. Il n’y a ni moyenne entre orientations, ni sélection de caractéristiques, ni mise à l’échelle apprise.

Vérification analytique indépendante : pour une matrice 2×2 uniforme dont les quatre coefficients valent `0.25`, les six résultats sont respectivement `[0.25, 0.5, 0.0, 0.25, 0.75, 2.0]`. Pour une matrice diagonale 2×2 de coefficients `0.5`, ils valent `[0.5, 0.0, 1.0, 0.25, 1.0, 1.0]`. Ce sont des exemples mathématiques, pas des performances expérimentales sur DTD.

## Génération du dataset numérique local

Depuis la racine du dépôt :

```powershell
& .\.venv\Scripts\python.exe -m scripts.extract_features
# Pour une nouvelle sortie, sans remplacer le CSV déjà présent :
& .\.venv\Scripts\python.exe -m scripts.extract_features --output data/processed/dtd_split1_features_v2.csv
```

Le script lit par défaut `data/metadata/dtd_split1_clean_manifest.csv` et vérifie son empreinte par rapport au rapport d’intégrité existant. Il parcourt les lignes dans leur ordre initial et produit `data/processed/dtd_split1_features.csv`. Le résultat local vérifié contient **944 lignes de données et 76 colonnes : 72 valeurs numériques, plus `image_path`, `sha256`, `label` et `partition`**. Les chemins sont relatifs à la racine du dépôt. La partition exportée est exclusivement `experimental_split` du manifeste.

Les effectifs restent de 315/315/314 pour entraînement/validation/test. `dotted` contient 35/35/34 images ; chacune des sept autres classes conserve 40/40/40 images. Les 944 lignes contiennent chacune 72 valeurs numériques finies. Les images ne sont ni rééquilibrées ni redistribuées. Les étiquettes et noms de partitions sont copiés pour la traçabilité et n’entrent jamais dans le calcul des caractéristiques. `extract_image_features(path)` reçoit uniquement un chemin d’image ; `extract_dataset(manifest, output)` effectue les contrôles et l’export.

Avant l’écriture, le script vérifie les classes, partitions, chemins, SHA-256, dimensions et doublons du manifeste, puis la lisibilité de chaque image et son empreinte avant et après calcul. Il accumule les lignes en mémoire avant de créer exclusivement le nouveau CSV : une image manquante ou invalide n’entraîne pas la publication d’un CSV partiel. Tout fichier de sortie existant est refusé ; il faut choisir un nouveau nom plutôt que l’écraser. Les CSV sont UTF-8, à fins de ligne LF, et les flottants utilisent 17 chiffres significatifs pour permettre une relecture fidèle.

`data/processed/` est déjà ignoré par `.gitignore`. Aucun CSV de caractéristiques ni aucune image ne doivent être ajoutés à Git. Aucun paquet supplémentaire n’est installé pour cette phase. Les formules et l’ordre des colonnes sont vérifiés sur des cas analytiques, la reproductibilité est contrôlée sur des exports de test et deux images réelles de chaque partition sont testées. Les partitions et formules restent fixes pendant l’extraction. Les étiquettes sont utilisées ensuite uniquement comme cibles de classification ; la phase 06 exploite le CSV sans le modifier.

Les descripteurs dépendent de la quantification et des décalages retenus ; les offsets diagonaux identiques aux distances 1 et 2 peuvent produire des colonnes redondantes. Le vecteur concaténé n’est pas invariant par rotation. L’absence de fuite est limitée aux doublons exacts détectés par SHA-256, et les classes DTD décrivent des attributs perceptifs plutôt que des matériaux physiques. Ces limites restent applicables au CSV numérique.

## Chaîne de traitement : étapes réalisées et prévues

1. **Chargement des images — implémenté :** lire une image avec OpenCV, vérifier sa lisibilité et conserver ses dimensions natives. Le manifeste expérimental fournit les chemins et les étiquettes sans modification des originaux.
2. **Conversion en niveaux de gris — implémentée :** utiliser explicitement BGR ou RGB avec `cv2.cvtColor`.
3. **Quantification — implémentée :** appliquer une division entière par 16 pour produire les niveaux 0 à 15, sans redimensionnement.
4. **Extraction des GLCM — implémentée :** calculer les 12 matrices symétriques normalisées avec scikit-image.
5. **Extraction des caractéristiques — implémentée :** calculer l’ASM, le contraste, la corrélation, la variance, l’IDM et l’entropie pour chaque matrice, puis exporter les 72 valeurs par image.
6. **Classification — implémentée :** comparer une machine à vecteurs de support (Support Vector Machine, SVM) RBF et une forêt aléatoire (Random Forest), ajustées exclusivement sur Train et sélectionnées sur Validation.
7. **Évaluation — réalisée :** mesurer une seule fois le modèle retenu sur Test et commenter les erreurs par classe à l’aide d’une matrice de confusion (Confusion Matrix).

La mise à l’échelle des caractéristiques (Feature Scaling) du SVM est ajustée uniquement sur les 315 images Train, dans un `Pipeline` avec `StandardScaler`. La forêt ne comporte pas de scaler. Les deux familles utilisent les 72 colonnes numériques ; `image_path`, `sha256`, `label` et `partition` sont exclus des entrées.

## Configurations GLCM implémentées

- **Distances :** `1`, `2` et `3` pixels.
- **Orientations :** `0`, `45`, `90` et `135` degrés, correspondant à `0`, `pi/4`, `pi/2` et `3*pi/4` radians.
- **Nombre de configurations :** trois distances multipliées par quatre orientations donnent 12 matrices par image.
- **Vecteur de caractéristiques implémenté :** six descripteurs par matrice produisent 72 valeurs par image, concaténées sans agrégation.

Les distances et les angles suivent les décalages entiers documentés et testés plus haut. Une agrégation des orientations ou d’autres stratégies pourront être comparées ultérieurement ; l’invariance par rotation n’est pas présumée. Le vecteur actuel contient les 72 caractéristiques mesurées pour chaque image du manifeste expérimental.

## Application envisagée : classification de textures de matériaux

L’application visée consiste à attribuer une catégorie de matériau à une image de surface à partir de sa texture. Le bois, le tissu, la pierre et le métal sont des exemples illustratifs de catégories d’application possibles ; ils ne constituent ni un jeu de données sélectionné ni un ensemble d’étiquettes établi.

L’expérience actuelle utilise les huit attributs perceptifs DTD sélectionnés. Ces étiquettes ne sont pas des identités de matériaux physiques ; les performances mesurées ne démontrent donc pas une identification du bois, du métal ou de la pierre.

## Technologies utilisées et prévues

- **Python :** implémentation principale et orchestration des expériences.
- **NumPy :** tableaux numériques et calcul des caractéristiques.
- **OpenCV :** chargement et prétraitement des images.
- **scikit-image :** calcul des GLCM et des propriétés de texture prises en charge.
- **scikit-learn :** classification, chaînes de prétraitement, sélection de modèles et évaluation.
- **Matplotlib :** visualisation des images, des caractéristiques de texture et des résultats d’évaluation.
- **Streamlit :** future interface de démonstration interactive.

Les versions actuellement utilisées et les instructions d’installation figurent plus haut. NumPy, OpenCV, scikit-image, scikit-learn et Matplotlib sont effectivement utilisés. Streamlit reste prévu. Aucune interface applicative n’est implémentée.

## Phase 06 — protocole et résultats de classification

Le [protocole figé](docs/phase06_protocol.md) sépare strictement **Train : 315**, **Validation : 315** et **Test : 314**. L’audit confirme 944 lignes, 72 colonnes numériques finies dans l’ordre exact de `FEATURE_COLUMNS`, quatre métadonnées, huit classes, zéro chemin ou SHA-256 répété et zéro vecteur numérique exactement dupliqué. Les partitions ne sont jamais redistribuées. L’absence de fuite de données (Data Leakage) concerne les doublons exacts ; les quasi-doublons et sources physiques communes restent une limite.

![Distribution inchangée des classes](docs/screenshots/06_classification/distribution_des_classes.png)

Dix-huit configurations prédéfinies sont ajustées uniquement sur Train : 12 SVM (`C` parmi `0.1, 1, 10, 100`, `gamma` parmi `scale, 0.01, 0.1`) et six forêts (200 arbres, profondeur `None` ou `12`, feuille minimale `1, 2, 4`). La graine vaut 42 et la forêt utilise `n_jobs=1`. Validation suffit à cette comparaison ; aucune validation croisée ni aucun réajustement sur Train + Validation n’est effectué.

La sélection maximise le **F1 macro sur Validation**, puis l’exactitude équilibrée en cas d’égalité, puis l’identifiant de configuration par ordre lexical. Le meilleur SVM utilise **`C=100`, `gamma=0.01`** ; la meilleure forêt utilise **`max_depth=12`, `min_samples_leaf=2`**. Le SVM est retenu avant tout calcul prédictif sur Test.

![Comparaison des modèles sur Validation](docs/screenshots/06_classification/comparaison_modeles_validation.png)

Les métriques sont l’exactitude (Accuracy), la précision macro (Macro Precision), le rappel macro (Macro Recall), le F1 macro et l’exactitude équilibrée (Balanced Accuracy). Dans ce problème multiclasse, l’exactitude équilibrée coïncide avec le rappel macro. Les rapports par classe comprennent également les moyennes pondérées ; les divisions indéfinies contribuent pour zéro (`zero_division=0`).

![Mesures de validation et évaluation finale séparées](docs/screenshots/06_classification/tableau_des_metriques.png)

Sur Validation, le F1 macro est **51,05 % pour le SVM** et **47,76 % pour la forêt**. Le seul SVM sélectionné est évalué une fois sur Test : **168/314 prédictions correctes**, soit **53,50 % d’exactitude** et **52,91 % de F1 macro**. Aucun score Test de la forêt n’est calculé. Ces mesures sur un unique découpage ne constituent pas une preuve de supériorité statistique générale.

![Matrice de confusion du Test final](docs/screenshots/06_classification/matrice_confusion_test_final.png)

Le rappel varie de **32,5 % pour `woven`** à **80 % pour `knitted`**. Les résultats complets, limites et commentaires figurent dans le [rapport de phase 06](docs/phase06_results.md). Les [résultats Validation](docs/results/06_classification/validation.json) et le [rapport Test final](docs/results/06_classification/test_final.json) conservent les valeurs complètes et la provenance, sans publier les images ni le CSV local.

### Fonctions et commandes

`audit_feature_csv` vérifie le CSV contre le manifeste ; `make_pipeline` construit les estimateurs ; `fit_on_train` refuse les autres rôles ; `compare_on_validation` ne reçoit pas Test ; `evaluate_test_once` réserve une tentative exclusive avant la prédiction. Le modèle local et son marqueur sont ignorés par Git ; le pickle est réservé au modèle produit localement et vérifié par empreinte.

Commandes de l’expérience **déjà exécutée**, montrées pour expliquer le protocole :

```powershell
& .\.venv\Scripts\python.exe -m scripts.classify_textures --stage validation
& .\.venv\Scripts\python.exe -m scripts.classify_textures --stage test
```

Ces commandes refusent les sorties existantes ; une seconde tentative sur Test est interdite. Ne pas supprimer le marqueur pour régénérer des figures. Le [rapport](docs/phase06_results.md) explique comment reproduire uniquement la sélection dans une copie isolée du protocole.

## Phase 07 — sélection de caractéristiques et redondance

Le [protocole figé](docs/phase07_protocol.md) compare quatre stratégies sur les **315 Train uniquement**, avec les mêmes quinze plis externes stratifiés (5 plis × 3 répétitions, graine 42) et le même SVM RBF (`C=100`, `gamma=0.01`). Chaque sélection et chaque StandardScaler sont ajustés dans l’apprentissage concerné ; D recherche K par CV interne à trois plis.

- **A — 72 originales :** F1 macro CV **51,22 ± 5,65 %**.
- **B — 60 après retrait des doublons exacts :** **53,02 ± 3,72 %** ; stratégie retenue sur Train.
- **C — 13 à 18 par composantes de corrélations :** **49,78 ± 5,16 %**.
- **D — 20 à 60 par information mutuelle et CV imbriquée :** **52,20 ± 6,81 %**.

Les dispersions sont des écarts-types de plis qui se chevauchent, pas des intervalles de confiance. Le [tableau CSV](docs/results/07_feature_selection/comparison.csv) donne aussi l’exactitude et l’exactitude équilibrée ; le [rapport détaillé](docs/phase07_results.md) distingue redondance exacte, corrélation et utilité prédictive.

![Comparaison des quatre stratégies sur Train](docs/screenshots/07_feature_selection/comparaison_quatre_experiences.png)

**Le gain CV de B ne se confirme pas sur Validation.** Après choix figé sur Train et ajustement sur Train complet, B obtient **49,92 % de F1 macro et 50,48 % d’exactitude**, contre 51,05 % et 51,43 % pour la référence historique de phase 06. Validation est réutilisée comme contrôle de développement, pas comme test indépendant. La référence de phase 06 n’est pas remplacée.

Les douze colonnes supprimées par B proviennent des distances 1 et 2 aux diagonales 45° et 135°, dont les décalages entiers sont identiques. À la demande explicite de l’utilisateur, leur égalité est vérifiée sur **Train + Validation (630 lignes)** ; aucune vérification empirique sur les valeurs Test n’est revendiquée. Les 72 caractéristiques d’origine, le CSV, les images et les partitions restent intacts. Aucune nouvelle évaluation Test n’a lieu.

![Classement par information mutuelle sur les apprentissages Train](docs/screenshots/07_feature_selection/classement_information_mutuelle.png)

Les étapes ci-dessous ont déjà été exécutées et refusent les sorties existantes :

```powershell
& .\.venv\Scripts\python.exe -m scripts.experiment_feature_selection --stage cv
& .\.venv\Scripts\python.exe -m scripts.experiment_feature_selection --stage validation
& .\.venv\Scripts\python.exe -m scripts.experiment_feature_selection --stage figures
```

Pour régénérer seulement les cinq PNG à 300 dpi dans un dossier neuf, sans entraînement ni prédiction :

```powershell
$env:MPLBACKEND = "Agg"
& .\.venv\Scripts\python.exe -m scripts.plot_feature_selection --output data/generated/07_feature_selection/figures_reproduites
```

Le [rapport Train](docs/results/07_feature_selection/train_cv.json) conserve les groupes, noms et scores par pli ; le [rapport Validation](docs/results/07_feature_selection/validation.json) reste séparé. Le modèle expérimental est local sous `data/models/07_feature_selection/`, ignoré par Git.

## Expérience complémentaire — quatre classes (phase 08)

Une dernière expérience sélectionne **`knitted`, `cracked`, `striped`, `fibrous`** exclusivement à partir de prédictions hors pli sur les 315 Train. Le score préalable `F1 moyen − 0,5 × écart-type` tient compte de la stabilité. Les 72 caractéristiques originales restent utilisées ; aucune image, annotation, partition ou caractéristique source n’est modifiée.

Sur le sous-ensemble de **160 Train**, le SVM atteint **66,88 ± 3,56 % d’exactitude CV**, contre **59,38 ± 9,38 %** pour la forêt aléatoire, sur les mêmes cinq plis stratifiés. Le SVM est figé avant le contrôle des **160 Validation** : **62,50 % d’exactitude et 62,86 % de F1 macro**.

**Le seuil exploratoire supérieur à 70 % n’est pas atteint (cas B).** Aucune classe ou aucun paramètre n’est changé après cette mesure. Validation reste un contrôle secondaire de développement déjà utilisé ; la tâche à quatre classes, sélectionnée pour sa reconnaissance sur Train, n’est pas directement comparable à celle à huit classes. Les résultats initiaux des phases 06–07 restent la référence principale et sont intégralement conservés. Aucun nouveau score Test n’est calculé.

Consulter le [protocole figé](docs/phase08_four_class_protocol.md), le [bilan et la justification des classes](docs/phase08_four_class_results.md), le [classement Train](docs/results/08_four_class/class_ranking.csv) et la [comparaison des modèles](docs/results/08_four_class/model_comparison.csv).

![Contrôle Validation unique à quatre classes](docs/screenshots/08_four_class/matrice_confusion_validation.png)

Cette expérience est présentable comme résultat exploratoire et analyse des limites, sans annoncer une réussite à 70 %. Les six figures à 300 dpi sont reproductibles depuis les rapports figés, sans nouveau calcul prédictif :

```powershell
$env:MPLBACKEND = "Agg"
& .\.venv\Scripts\python.exe -m scripts.plot_four_class --output data/generated/08_four_class/figures_reproduites
```

## Figures pour le rapport universitaire

Les **11 PNG des phases 03–06**, auxquels s’ajoutent **cinq PNG de phase 07 et six de phase 08 à 300 dpi**, possèdent un [inventaire et des sources](docs/screenshots/README.md). Sept présentent les résultats de classification. Quatre sont des régénérations rétrospectives des audits et exemples synthétiques des phases précédentes, clairement identifiées ; aucune capture historique n’est inventée.

![Niveaux de gris, quantification et GLCM — exemple régénéré](docs/screenshots/04_pretraitement_glcm/pretraitement_synthetique_regenere.png)

![Six descripteurs — exemples analytiques régénérés](docs/screenshots/05_caracteristiques/descripteurs_exemples_synthetiques.png)

Pour reproduire les figures depuis les JSON figés, sans entraînement ni nouvelle prédiction Test, choisir un répertoire neuf :

```powershell
$env:MPLBACKEND = "Agg"
& .\.venv\Scripts\python.exe -m scripts.generate_figures --output-root data/generated/figures_reproduites
```

Les originaux restent intacts ; aucun fichier existant n’est écrasé. Les figures scientifiques remplacent les captures inutiles de terminal ou de code. La phase 09 ajoute séparément vingt captures réelles de l’application ; elle ne remplace aucune figure historique.

## Feuille de route du projet

- [x] Établir la documentation initiale du dépôt et le périmètre scientifique prévu.
- [x] Préparer DTD, documenter son usage pour la recherche et séparer les doublons exacts.
- [x] Établir la structure minimale du projet Python et les spécifications des dépendances.
- [x] Implémenter le chargement des images, la conversion en niveaux de gris et la quantification.
- [x] Implémenter les 12 GLCM à 16 niveaux et vérifier les conventions de décalage.
- [x] Implémenter et valider les six descripteurs sur de petits exemples vérifiables analytiquement.
- [x] Définir des partitions expérimentales reproductibles sans doublons exacts.
- [x] Définir l’ordre des 72 caractéristiques et exporter les 944 lignes sans modifier les partitions.
- [x] Ajuster les classifieurs uniquement sur Train et choisir leurs hyperparamètres sur Validation.
- [x] Évaluer une fois la chaîne retenue sur Test et documenter ses limites.
- [x] Produire des rapports JSON et des figures scientifiques reproductibles.
- [x] Comparer quatre stratégies de sélection sur Train, documenter les redondances et le contrôle Validation de phase 07.
- [x] Documenter l’expérience complémentaire à quatre classes et son résultat inférieur au seuil exploratoire de 70 %.
- [x] Construire la démonstration Streamlit en réutilisant la chaîne principale, avec tests et captures réelles.

## État du projet

**Étape actuelle : application Streamlit de phase 09 implémentée sur une branche dédiée, proposée en Pull Request sans fusion.**

La chaîne comprend la préparation auditée de DTD, le prétraitement, les 12 GLCM, les six descripteurs, le CSV local de 944 × 72 valeurs, les pipelines SVM / forêt, la sélection sur Validation et l’évaluation finale unique du SVM sur Test. Les 215 tests historiques sont conservés et 29 tests de services et d’interface sont ajoutés. Le seul cas sur images Test reste désélectionné conformément à la consigne. Les données officielles et les manifestes sont préservés ; données brutes, CSV de caractéristiques et modèles restent ignorés par Git.

Les limites concernent notamment les petits effectifs, l’unique séparation expérimentale, les quasi-doublons non audités et la sensibilité des descripteurs à l’échelle et à l’orientation. L’application expose ces limites et conserve la distinction entre huit classes, sélection de caractéristiques et expérience complémentaire à quatre classes. Aucun nouveau résultat ML n’est ajouté en phase 09.

## Licence

Consulter [LICENSE](LICENSE) pour connaître les conditions de licence du dépôt.
