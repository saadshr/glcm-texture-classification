# Classification de textures par GLCM

GLCM Texture Classification est un mini-projet universitaire Python consacré à la classification de textures par matrices de cooccurrence des niveaux de gris (Gray-Level Co-occurrence Matrix, GLCM). **Le prétraitement et le calcul des GLCM sont implémentés et testés.** Les descripteurs de Haralick, l’apprentissage automatique supervisé (Supervised Machine Learning), la classification et Streamlit restent des phases futures.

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

Le prétraitement, la quantification et le calcul des GLCM sont réalisés dans cette phase. L’extraction des caractéristiques (Feature Extraction), les modèles, les métriques de classification et l’interface restent prévus ; les objectifs ne constituent pas des résultats expérimentaux.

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
  visualization.py      # figure Matplotlib à quatre panneaux
examples/
  glcm_demo.py          # exemple synthétique 4x4 exécutable
tests/
  test_image_processing.py
  test_create_leakage_free_splits.py
scripts/               # préparation et nettoyage du dataset, inchangés
data/metadata/         # manifestes et audits, inchangés
```

- `load_image(path)` décode une image en BGR `uint8` avec OpenCV. Python lit les octets et `cv2.imdecode` réalise le décodage, afin de prendre en charge les chemins accentués sous Windows. Le fichier source n’est jamais réécrit. `IMREAD_COLOR` demande trois canaux sur 8 bits ; les éventuels canaux alpha sont ignorés et les fichiers en niveaux de gris sont décodés sur trois canaux. `IMREAD_IGNORE_ORIENTATION` évite une rotation EXIF automatique et préserve les dimensions natives utilisées dans le manifeste.
- `to_grayscale(image, color_order="BGR")` utilise `cv2.cvtColor`. Une entrée RGB exige explicitement `color_order="RGB"`. Une entrée déjà en niveaux de gris est copiée.
- `quantize_grayscale(gray)` calcule `gray // 16` : 0–15 donnent 0, 16–31 donnent 1, et 240–255 donnent 15. Les intervalles sont fixes ; il n’y a ni ajustement à l’image ni apprentissage d’une échelle.
- `compute_glcm(quantized, symmetric=True, normed=True)` renvoie les 12 matrices sous la forme `(16, 16, 3, 4)`.
- `plot_preprocessing(image_bgr)` renvoie une figure affichant l’original en RGB, les niveaux de gris, la quantification et une GLCM. `distance_index` et `angle_index` permettent de sélectionner la matrice représentée. L’appelant choisit de montrer ou de sauvegarder la figure.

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

pytest découvre aussi les 16 tests unitaires existants de nettoyage. Les nouveaux tests couvrent les couleurs BGR/RGB connues, les 256 intensités possibles, les chemins accentués, les dimensions EXIF, les fichiers absents ou indécodables, les tableaux invalides, les matrices constantes, la symétrie, la normalisation, la reproductibilité, le comptage manuel des 12 décalages avec les quatre combinaisons de paramètres, et le rendu PNG sans interface graphique. Aucun test n’entraîne de modèle ni ne modifie le dataset.

Sources techniques : [graycomatrix — scikit-image](https://scikit-image.org/docs/0.26.x/api/skimage.feature.html#skimage.feature.graycomatrix), [conversions de couleur — OpenCV](https://github.com/opencv/opencv/blob/5.x/modules/imgproc/doc/colors.markdown), [imshow — Matplotlib](https://matplotlib.org/3.10.8/api/_as_gen/matplotlib.axes.Axes.imshow.html).

## Caractéristiques de texture de Haralick

L’ensemble de caractéristiques prévu comprend les six descripteurs suivants. Dans les définitions ci-dessous, `P(i, j)` est une GLCM normalisée, les indices vont de `0` à `L - 1` et chaque double somme porte sur toutes les entrées `(i, j)`.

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

L’ASM mesure la concentration des probabilités de cooccurrence. Des valeurs plus élevées indiquent une distribution concentrée sur un nombre plus restreint d’entrées. L’ASM sera distingué de l’énergie, couramment définie comme la racine carrée de l’ASM.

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

La corrélation mesure la dépendance linéaire entre les niveaux de gris appariés. La formule n’est pas définie si l’un des écarts-types marginaux est nul. Une règle cohérente de traitement de ces cas sera spécifiée et testée avant l’entraînement.

### Variance

```text
Variance = sum_i sum_j (i - mu_x)^2 * P(i, j)
```

Le projet prévoit d’utiliser la convention de variance marginale selon les lignes, qui mesure la dispersion des niveaux de gris autour de `mu_x`. Les conventions de variance de Haralick pouvant différer, la définition retenue restera explicite dans l’implémentation et la configuration des expériences.

### Moment inverse des différences (Inverse Difference Moment, IDM)

```text
IDM = sum_i sum_j P(i, j) / (1 + (i - j)^2)
```

L’IDM privilégie les cooccurrences proches de la diagonale principale et décrit la similarité locale des niveaux de gris. Des mesures d’homogénéité apparentées peuvent employer d’autres dénominateurs ; l’implémentation prévue suivra la définition fondée sur le carré de la différence ci-dessus.

### Entropie (Entropy)

```text
Entropy = -sum_i sum_j P(i, j) * log2(P(i, j))
```

L’entropie mesure l’incertitude de la distribution des cooccurrences. Les entrées de probabilité nulle contribuent pour zéro et les logarithmes en base 2 expriment l’entropie en bits.

## Chaîne de traitement : étapes réalisées et prévues

1. **Chargement des images — implémenté :** lire une image avec OpenCV, vérifier sa lisibilité et conserver ses dimensions natives. Le manifeste expérimental fournit les chemins et les étiquettes ; aucun entraînement par lot n’est lancé.
2. **Conversion en niveaux de gris — implémentée :** utiliser explicitement BGR ou RGB avec `cv2.cvtColor`.
3. **Quantification — implémentée :** appliquer une division entière par 16 pour produire les niveaux 0 à 15, sans redimensionnement.
4. **Extraction des GLCM — implémentée :** calculer les 12 matrices symétriques normalisées avec scikit-image.
5. **Extraction des caractéristiques :** calculer l’ASM, le contraste, la corrélation, la variance, l’IDM et l’entropie pour chaque matrice.
6. **Classification :** entraîner et comparer des modèles supervisés de référence, par exemple une machine à vecteurs de support (Support Vector Machine) et une forêt aléatoire (Random Forest). Le choix final des estimateurs et des hyperparamètres reste à établir.
7. **Évaluation :** mesurer les performances sur les données réservées et examiner les erreurs par classe à l’aide d’une matrice de confusion (Confusion Matrix).

Lorsque l’estimateur l’exige, la mise à l’échelle des caractéristiques (Feature Scaling) sera ajustée uniquement sur les données d’entraînement. La représentation finale des caractéristiques sera définie avant la comparaison des modèles ; la concaténation des caractéristiques de chaque configuration constitue la référence initialement proposée.

## Configurations GLCM implémentées

- **Distances :** `1`, `2` et `3` pixels.
- **Orientations :** `0`, `45`, `90` et `135` degrés, correspondant à `0`, `pi/4`, `pi/2` et `3*pi/4` radians.
- **Nombre de configurations :** trois distances multipliées par quatre orientations donnent 12 matrices par image.
- **Vecteur de caractéristiques proposé :** six descripteurs par matrice produiraient 72 valeurs par image en cas de concaténation sans agrégation.

Les distances et les angles suivent les décalages entiers documentés et testés plus haut. Une agrégation des orientations ou d’autres stratégies pourront être comparées ultérieurement ; l’invariance par rotation n’est pas présumée. Le vecteur proposé de 72 caractéristiques reste théorique : aucun descripteur n’est encore extrait.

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
- [ ] Implémenter et valider les six descripteurs sur de petits exemples vérifiables analytiquement.
- [x] Définir des partitions expérimentales reproductibles sans doublons exacts.
- [ ] Définir les représentations des caractéristiques.
- [ ] Entraîner et comparer les classifieurs de référence en sélectionnant les modèles uniquement à partir des données d’entraînement.
- [ ] Évaluer la chaîne retenue sur les données réservées et documenter ses limites.
- [ ] Construire la démonstration Streamlit après validation de la chaîne principale.

## État du projet

**Étape actuelle : prétraitement et calcul des matrices GLCM.**

Le dataset DTD est préparé et audité ; son manifeste expérimental contient 944 références uniques selon SHA-256. Le prétraitement, les 12 GLCM, un exemple synthétique, les visualisations et les tests sont implémentés. Les descripteurs de texture, les modèles de classification, les scripts d’évaluation prédictive et l’interface Streamlit restent prévus. Aucun résultat de classification n’est revendiqué.

L’extraction et la validation des descripteurs de Haralick pourront constituer une phase ultérieure distincte. Cette phase s’arrête au prétraitement et aux matrices GLCM ; aucune fonctionnalité de classification ou d’interface n’est commencée.

## Licence

Consulter [LICENSE](LICENSE) pour connaître les conditions de licence du dépôt.
