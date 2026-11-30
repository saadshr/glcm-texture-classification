# Classification de textures par GLCM

GLCM Texture Classification est un mini-projet universitaire Python consacré à la classification de textures par matrices de cooccurrence des niveaux de gris (Gray-Level Co-occurrence Matrix, GLCM). **Le prétraitement, les GLCM et les six descripteurs de texture sont implémentés et testés.** Les 944 images du manifeste expérimental disposent de 72 caractéristiques chacune. L’apprentissage automatique supervisé (Supervised Machine Learning), la classification et Streamlit restent des phases futures.

Le sous-ensemble DTD expérimental préparé contient 944 images uniques selon SHA-256, réparties en 315 images d’entraînement, 315 de validation et 314 de test. L’audit officiel conserve les 960 chemins initiaux et documente les 16 paires dupliquées, dont 8 inter-partitions. Les images et annotations officielles restent intactes. La garantie concerne les doublons exacts, pas les quasi-doublons. Consulter le [rapport de nettoyage](docs/data_cleaning_report.md) et le [répertoire de données](data/README.md). Aucun modèle n’a été entraîné et aucun score de classification n’est disponible.

## Problématique et motivation

Les matériaux peuvent différer par la rugosité, la régularité, la granularité et la structure directionnelle de leur surface. Ces propriétés visuelles peuvent être difficiles à représenter à partir des seules intensités des pixels ou de statistiques globales d’intensité.

Les descripteurs GLCM résument les relations spatiales entre niveaux de gris voisins. L’approche envisagée étudiera si ces statistiques de texture interprétables permettent de distinguer des catégories de matériaux selon un protocole expérimental reproductible. Les difficultés possibles comprennent les variations d’éclairage, l’échelle des images, l’orientation des surfaces et la variabilité au sein de chaque catégorie de matériaux.

## Objectifs du projet

Les objectifs prévus sont les suivants :

- Définir une chaîne reproductible de prétraitement et d’extraction de caractéristiques de texture.
- Calculer les GLCM pour plusieurs distances et orientations.
- Extraire les six descripteurs de texture de Haralick spécifiés.
- Entraîner et comparer des modèles de classification supervisée de référence pour les textures de matériaux.
- Évaluer les performances prédictives sur des données réservées à l’évaluation (Held-Out Data), à l’aide de métriques par classe.
- Étudier l’influence de la quantification et de la configuration GLCM sur les performances.
- Proposer une interface Streamlit pour examiner les images, les caractéristiques et les prédictions après validation de la chaîne de traitement principale.

Le prétraitement, la quantification, les GLCM et l’extraction des caractéristiques (Feature Extraction) sont réalisés. Les modèles, les métriques de classification et l’interface restent prévus ; aucune performance prédictive n’est revendiquée.

## Fondements scientifiques : matrice de cooccurrence des niveaux de gris

Une matrice de cooccurrence des niveaux de gris compte la fréquence d’apparition de paires de niveaux de gris à un décalage spatial donné dans une image. Pour une image en niveaux de gris quantifiée sur `L` niveaux, la GLCM est de dimension `L x L`. L’entrée `C(i, j; d, theta)` compte les paires de pixels valides dont le pixel de référence a le niveau `i` et dont le voisin, à la distance `d` et à l’orientation `theta`, a le niveau `j`.

La normalisation des effectifs fournit une distribution de probabilité conjointe :

```text
P(i, j) = C(i, j) / sum_i sum_j C(i, j)
```

La somme des coefficients de chaque matrice normalisée non vide vaut un. Des décalages différents décrivent des relations spatiales différentes ; la caractérisation d’une texture nécessite donc généralement plusieurs GLCM.

L’implémentation actuelle utilise 16 niveaux, une symétrisation et une normalisation par matrice. La quantification réduit la taille des matrices et peut influer sur la sensibilité aux textures. Les conventions de décalage et les limites aux bords sont détaillées ci-dessous ; la comparaison expérimentale de configurations n’est pas encore réalisée.

## Installation et environnement

Environnement vérifié sous Windows : Python 3.12.1, NumPy 2.4.3, OpenCV 5.0.0.93, scikit-image 0.26.0, Matplotlib 3.10.8, Pillow 12.1.1 et pytest 9.2.0. Les dépendances directes sont spécifiées dans [requirements.txt](requirements.txt) et [requirements-dev.txt](requirements-dev.txt). Pillow sert aux audits de données et aux tests ; scikit-learn et Streamlit ne sont pas nécessaires à cette phase.

Depuis la racine du dépôt, pour un nouvel environnement :

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
& .\.venv\Scripts\python.exe -m pytest -q
```

Dans l’environnement local utilisé pour cette phase, les bibliothèques déjà présentes sont réutilisées par un environnement créé avec `--system-site-packages`. Seuls scikit-image, pytest et leurs dépendances transitives manquantes ont été ajoutés localement. Les versions ci-dessus décrivent l’environnement testé ; les dépendances transitives ne constituent pas un verrouillage complet de l’environnement.

## Architecture minimale et fonctions implémentées

```text
glcm_texture/
  __init__.py
  preprocessing.py      # lecture, conversion et quantification
  glcm.py               # appel validé à graycomatrix
  features.py           # six descripteurs NumPy et ordre fixe des 72 colonnes
  visualization.py      # figure Matplotlib à quatre panneaux
examples/
  glcm_demo.py          # exemple synthétique 4x4 exécutable
tests/
  test_image_processing.py
  test_create_leakage_free_splits.py
  test_features.py
  test_feature_extraction.py
scripts/
  prepare_dtd.py
  create_leakage_free_splits.py
  extract_features.py   # export local, sans modification du manifeste
data/metadata/         # manifestes et audits, inchangés
data/processed/        # CSV de caractéristiques local, ignoré par Git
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
& .\.venv\Scripts\python.exe -m pytest -q
# Vérification du dataset existant sans régénération ni écrasement.
& .\.venv\Scripts\python.exe scripts/create_leakage_free_splits.py --verify --seed 42
```

La suite locale comprend 158 tests, dont les 16 tests initiaux de nettoyage et les tests de traitement d’image. Les tests couvrent les couleurs BGR/RGB connues, les 256 intensités possibles, les chemins accentués, les dimensions EXIF, les fichiers absents ou indécodables, les tableaux invalides, les matrices constantes, la symétrie, la normalisation, la reproductibilité, le comptage manuel des 12 décalages avec les quatre combinaisons de paramètres, et le rendu PNG sans interface graphique. Les tests des descripteurs utilisent des résultats analytiques indépendants ; ceux de l’export vérifient la traçabilité, les erreurs, le refus d’écrasement et la reproductibilité du CSV. Deux images réelles de chaque partition sont également vérifiées : ces trois tests d’intégration sont ignorés si le dataset local est absent. Lors de la validation locale, les 158 tests réussissent sans test ignoré. Aucun test n’entraîne de modèle ni ne modifie les données officielles.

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

`data/processed/` est déjà ignoré par `.gitignore`. Aucun CSV de caractéristiques ni aucune image ne doivent être ajoutés à Git. Aucun paquet supplémentaire n’est installé pour cette phase. Les formules et l’ordre des colonnes sont vérifiés sur des cas analytiques, la reproductibilité est contrôlée sur des exports de test et deux images réelles de chaque partition sont testées. Les partitions et formules restent fixes ; aucune exploitation des étiquettes, optimisation sur la validation ou évaluation de modèle n’a lieu.

Les descripteurs dépendent de la quantification et des décalages retenus ; les offsets diagonaux identiques aux distances 1 et 2 peuvent produire des colonnes redondantes. Le vecteur concaténé n’est pas invariant par rotation. L’absence de fuite est limitée aux doublons exacts détectés par SHA-256, et les classes DTD décrivent des attributs perceptifs plutôt que des matériaux physiques. Ces limites restent applicables au CSV numérique.

## Chaîne de traitement : étapes réalisées et prévues

1. **Chargement des images — implémenté :** lire une image avec OpenCV, vérifier sa lisibilité et conserver ses dimensions natives. Le manifeste expérimental fournit les chemins et les étiquettes ; aucun entraînement par lot n’est lancé.
2. **Conversion en niveaux de gris — implémentée :** utiliser explicitement BGR ou RGB avec `cv2.cvtColor`.
3. **Quantification — implémentée :** appliquer une division entière par 16 pour produire les niveaux 0 à 15, sans redimensionnement.
4. **Extraction des GLCM — implémentée :** calculer les 12 matrices symétriques normalisées avec scikit-image.
5. **Extraction des caractéristiques — implémentée :** calculer l’ASM, le contraste, la corrélation, la variance, l’IDM et l’entropie pour chaque matrice, puis exporter les 72 valeurs par image.
6. **Classification :** entraîner et comparer des modèles supervisés de référence, par exemple une machine à vecteurs de support (Support Vector Machine) et une forêt aléatoire (Random Forest). Le choix final des estimateurs et des hyperparamètres reste à établir.
7. **Évaluation :** mesurer les performances sur les données réservées et examiner les erreurs par classe à l’aide d’une matrice de confusion (Confusion Matrix).

Lorsque l’estimateur l’exigera, la mise à l’échelle des caractéristiques (Feature Scaling) sera ajustée uniquement sur les données d’entraînement. La représentation actuelle concatène les six caractéristiques de chaque configuration ; aucune transformation apprise n’est appliquée dans cette phase.

## Configurations GLCM implémentées

- **Distances :** `1`, `2` et `3` pixels.
- **Orientations :** `0`, `45`, `90` et `135` degrés, correspondant à `0`, `pi/4`, `pi/2` et `3*pi/4` radians.
- **Nombre de configurations :** trois distances multipliées par quatre orientations donnent 12 matrices par image.
- **Vecteur de caractéristiques implémenté :** six descripteurs par matrice produisent 72 valeurs par image, concaténées sans agrégation.

Les distances et les angles suivent les décalages entiers documentés et testés plus haut. Une agrégation des orientations ou d’autres stratégies pourront être comparées ultérieurement ; l’invariance par rotation n’est pas présumée. Le vecteur actuel contient les 72 caractéristiques mesurées pour chaque image du manifeste expérimental.

## Application envisagée : classification de textures de matériaux

L’application visée consiste à attribuer une catégorie de matériau à une image de surface à partir de sa texture. Le bois, le tissu, la pierre et le métal sont des exemples illustratifs de catégories d’application possibles ; ils ne constituent ni un jeu de données sélectionné ni un ensemble d’étiquettes établi.

Le plan initial prévoit de définir un jeu de données approprié, sa licence, ses classes, ses conditions d’acquisition et ses effectifs avant le début des expériences. Toute affirmation future sur les performances sera limitée aux données évaluées et aux conditions expérimentales retenues.

## Technologies utilisées et prévues

- **Python :** implémentation principale et orchestration des expériences.
- **NumPy :** tableaux numériques et calcul des caractéristiques.
- **OpenCV :** chargement et prétraitement des images.
- **scikit-image :** calcul des GLCM et des propriétés de texture prises en charge.
- **scikit-learn :** classification, chaînes de prétraitement, sélection de modèles et évaluation.
- **Matplotlib :** visualisation des images, des caractéristiques de texture et des résultats d’évaluation.
- **Streamlit :** future interface de démonstration interactive.

Les versions actuellement utilisées et les instructions d’installation figurent plus haut. NumPy, OpenCV, scikit-image et Matplotlib sont utilisés pour cette phase ; scikit-learn et Streamlit restent prévus et ne sont pas requis. Aucune interface applicative n’est implémentée.

## Méthodologie d’évaluation prévue

L’évaluation future utilisera les partitions expérimentales déjà figées, sans redistribution aléatoire. Elles séparent les contenus identiques selon SHA-256 afin de réduire la fuite de données (Data Leakage). Les quasi-doublons et sources physiques communes restent une limite de l’audit ; leur indépendance n’est pas démontrée.

La sélection des modèles et le réglage des hyperparamètres utiliseront les données d’entraînement avec une stratégie appropriée de validation croisée (Cross-Validation). Les opérations de prétraitement apprises seront ajustées dans chaque pli d’entraînement. Le jeu de test restera séparé du réglage et servira à l’évaluation finale.

Les métriques prévues sont les suivantes :

- **Exactitude (Accuracy) :** proportion globale de prédictions correctes.
- **Précision (Precision) :** pour chaque classe, proportion de prédictions positives qui sont correctes.
- **Rappel (Recall) :** pour chaque classe, proportion de positifs réels correctement identifiés.
- **Score F1 (F1-score) :** moyenne harmonique de la précision et du rappel.
- **Matrice de confusion :** effectifs des classes prédites en fonction des classes réelles, afin de mettre en évidence les erreurs récurrentes.

Les rapports présenteront la précision, le rappel, le score F1 et l’effectif (Support) de chaque classe, ainsi que les moyennes macro et pondérées. La règle appliquée en cas de division par zéro sera précisée. Les comptes rendus expérimentaux incluront la logique de partitionnement, les graines aléatoires, les paramètres de prétraitement, les configurations GLCM, les définitions des caractéristiques et les paramètres des modèles. Aucun score n’est actuellement disponible.

## Feuille de route du projet

- [x] Établir la documentation initiale du dépôt et le périmètre scientifique prévu.
- [x] Préparer DTD, documenter son usage pour la recherche et séparer les doublons exacts.
- [x] Établir la structure minimale du projet Python et les spécifications des dépendances.
- [x] Implémenter le chargement des images, la conversion en niveaux de gris et la quantification.
- [x] Implémenter les 12 GLCM à 16 niveaux et vérifier les conventions de décalage.
- [x] Implémenter et valider les six descripteurs sur de petits exemples vérifiables analytiquement.
- [x] Définir des partitions expérimentales reproductibles sans doublons exacts.
- [x] Définir l’ordre des 72 caractéristiques et exporter les 944 lignes sans modifier les partitions.
- [ ] Entraîner et comparer les classifieurs de référence en sélectionnant les modèles uniquement à partir des données d’entraînement.
- [ ] Évaluer la chaîne retenue sur les données réservées et documenter ses limites.
- [ ] Construire la démonstration Streamlit après validation de la chaîne principale.

## État du projet

**Étape actuelle : extraction des six descripteurs et construction du dataset numérique.**

Le dataset DTD est préparé et audité ; son manifeste expérimental contient 944 références uniques selon SHA-256. Le prétraitement, les 12 GLCM, les six descripteurs, l’export local de 72 valeurs par image, les exemples, les visualisations et les tests sont implémentés. Les modèles de classification, les scripts d’évaluation prédictive et l’interface Streamlit restent prévus. Aucun résultat de classification n’est revendiqué.

Cette phase s’arrête au dataset numérique vérifié. Aucune fonctionnalité de classification, d’entraînement ou d’interface n’est commencée.

## Licence

Consulter [LICENSE](LICENSE) pour connaître les conditions de licence du dépôt.
