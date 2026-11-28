# Classification de textures par GLCM

GLCM Texture Classification est un projet Python dont l’objectif est de classer des textures de matériaux à l’aide de matrices de cooccurrence des niveaux de gris (Gray-Level Co-occurrence Matrix, GLCM), de descripteurs de texture de Haralick et d’apprentissage automatique supervisé (Supervised Machine Learning).

Lors de l’initialisation décrite dans ce README, le dépôt contenait la documentation du projet, un `.gitignore` et un `LICENSE`. Le traitement des images, l’extraction des caractéristiques (Feature Extraction), l’entraînement des modèles, l’évaluation et l’interface utilisateur ne sont **pas encore implémentés**. À cette étape initiale, aucun jeu de données n’avait été sélectionné ou téléchargé et aucun résultat expérimental n’était disponible.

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

Ces objectifs décrivent des travaux futurs ; aucun ne correspond à une implémentation achevée.

## Fondements scientifiques : matrice de cooccurrence des niveaux de gris

Une matrice de cooccurrence des niveaux de gris compte la fréquence d’apparition de paires de niveaux de gris à un décalage spatial donné dans une image. Pour une image en niveaux de gris quantifiée sur `L` niveaux, la GLCM est de dimension `L x L`. L’entrée `C(i, j; d, theta)` compte les paires de pixels valides dont le pixel de référence a le niveau `i` et dont le voisin, à la distance `d` et à l’orientation `theta`, a le niveau `j`.

La normalisation des effectifs fournit une distribution de probabilité conjointe :

```text
P(i, j) = C(i, j) / sum_i sum_j C(i, j)
```

La somme des coefficients de chaque matrice normalisée non vide vaut un. Des décalages différents décrivent des relations spatiales différentes ; la caractérisation d’une texture nécessite donc généralement plusieurs GLCM.

L’implémentation documentera explicitement la quantification des niveaux de gris, les conventions de décalage, la gestion des bords, la symétrie des matrices et la normalisation. La quantification réduit la taille des matrices et peut influer sur la sensibilité aux textures. Les matrices symétriques combinent les comptages dans les deux sens d’une paire de pixels ; cette option reste à évaluer.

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

## Chaîne de traitement des images prévue

1. **Chargement des images :** lire les images et les étiquettes à partir d’une organisation du jeu de données à documenter ; vérifier la lisibilité des fichiers et les formats pris en charge.
2. **Conversion en niveaux de gris :** convertir les images couleur en niveaux de gris selon une convention cohérente d’ordre des canaux.
3. **Quantification :** ramener les intensités à un nombre configurable de niveaux de gris. Le nombre de niveaux et l’éventuelle politique de redimensionnement restent à déterminer expérimentalement.
4. **Extraction des GLCM :** calculer des matrices de cooccurrence normalisées pour les combinaisons de distances et d’orientations prévues.
5. **Extraction des caractéristiques :** calculer l’ASM, le contraste, la corrélation, la variance, l’IDM et l’entropie pour chaque matrice.
6. **Classification :** entraîner et comparer des modèles supervisés de référence, par exemple une machine à vecteurs de support (Support Vector Machine) et une forêt aléatoire (Random Forest). Le choix final des estimateurs et des hyperparamètres reste à établir.
7. **Évaluation :** mesurer les performances sur les données réservées et examiner les erreurs par classe à l’aide d’une matrice de confusion (Confusion Matrix).

Lorsque l’estimateur l’exige, la mise à l’échelle des caractéristiques (Feature Scaling) sera ajustée uniquement sur les données d’entraînement. La représentation finale des caractéristiques sera définie avant la comparaison des modèles ; la concaténation des caractéristiques de chaque configuration constitue la référence initialement proposée.

## Configurations GLCM prévues

- **Distances :** `1`, `2` et `3` pixels.
- **Orientations :** `0`, `45`, `90` et `135` degrés, correspondant à `0`, `pi/4`, `pi/2` et `3*pi/4` radians.
- **Nombre de configurations :** trois distances multipliées par quatre orientations donnent 12 matrices par image.
- **Vecteur de caractéristiques proposé :** six descripteurs par matrice produiraient 72 valeurs par image en cas de concaténation sans agrégation.

Les distances et les angles seront interprétés selon la convention de décalage en pixels entiers de la bibliothèque retenue. Les décalages diagonaux impliquent une discrétisation ; les décalages effectifs seront donc documentés et vérifiés. Une agrégation des orientations ou d’autres stratégies pourront être comparées ultérieurement ; l’invariance par rotation n’est pas présumée.

## Application envisagée : classification de textures de matériaux

L’application visée consiste à attribuer une catégorie de matériau à une image de surface à partir de sa texture. Le bois, le tissu, la pierre et le métal sont des exemples illustratifs de catégories d’application possibles ; ils ne constituent ni un jeu de données sélectionné ni un ensemble d’étiquettes établi.

Le plan initial prévoit de définir un jeu de données approprié, sa licence, ses classes, ses conditions d’acquisition et ses effectifs avant le début des expériences. Toute affirmation future sur les performances sera limitée aux données évaluées et aux conditions expérimentales retenues.

## Technologies prévues

- **Python :** implémentation principale et orchestration des expériences.
- **NumPy :** tableaux numériques et calcul des caractéristiques.
- **OpenCV :** chargement et prétraitement des images.
- **scikit-image :** calcul des GLCM et des propriétés de texture prises en charge.
- **scikit-learn :** classification, chaînes de prétraitement, sélection de modèles et évaluation.
- **Matplotlib :** visualisation des images, des caractéristiques de texture et des résultats d’évaluation.
- **Streamlit :** future interface de démonstration interactive.

Les versions des dépendances et les instructions d’installation seront ajoutées lorsque la première implémentation exécutable sera disponible. Aucun manifeste de dépendances ni aucune application exécutable ne sont fournis à ce stade.

## Méthodologie d’évaluation prévue

L’évaluation envisagée reposera sur une partition reproductible entre données d’entraînement et données de test réservées, avec stratification lorsque cela est possible. Si plusieurs images ou recadrages proviennent du même échantillon physique ou de la même image source, les observations apparentées resteront dans la même partition afin de réduire la fuite de données (Data Leakage).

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
- [ ] Définir les critères de sélection du jeu de données, les exigences de licence et les règles de regroupement des échantillons.
- [ ] Établir la structure du projet Python et les spécifications des dépendances.
- [ ] Implémenter le chargement des images, la conversion en niveaux de gris et la quantification.
- [ ] Implémenter l’extraction configurable des GLCM et vérifier les conventions de décalage.
- [ ] Implémenter et valider les six descripteurs sur de petits exemples vérifiables analytiquement.
- [ ] Définir des partitions reproductibles et les représentations des caractéristiques.
- [ ] Entraîner et comparer les classifieurs de référence en sélectionnant les modèles uniquement à partir des données d’entraînement.
- [ ] Évaluer la chaîne retenue sur les données réservées et documenter ses limites.
- [ ] Construire la démonstration Streamlit après validation de la chaîne principale.

## État du projet

**Étape décrite dans ce README : documentation initiale et conception.**

À l’initialisation, le dépôt fournissait ce README, `.gitignore` et `LICENSE`. La chaîne de traitement, les descripteurs de texture, les modèles de classification, les scripts d’évaluation et l’interface Streamlit restent prévus. Aucun jeu de données n’avait été téléchargé lors de cette initialisation, aucune dépendance n’y avait été installée et aucune expérience n’avait été réalisée.

La prochaine phase d’implémentation proposée dans ce plan initial est un module minimal de prétraitement et d’extraction configurable des GLCM, validé sur de petits tableaux synthétiques avant le développement des classifieurs.

## Licence

Consulter [LICENSE](LICENSE) pour connaître les conditions de licence du dépôt.
