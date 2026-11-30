# Rapport de nettoyage expérimental du jeu DTD

## Périmètre et audit recalculé

Cette séparation dérivée porte sur les huit catégories DTD sélectionnées. Les images et les annotations officielles restent intactes. Aucun fichier image n’est supprimé, déplacé, modifié ou copié. Seules des références sont écartées du nouveau manifeste.

Les 960 fichiers référencés ont été relus, vérifiés, intégralement décodés et hachés en SHA-256. Leurs dimensions et leurs appartenances officielles ont été comparées au CSV et aux annotations train1/val1/test1. L’audit confirme 944 contenus uniques et 16 paires identiques, toutes dans `dotted`, dont 8 paires inter-partitions officielles.

## Stratégie déterministe

La graine fixe est `42`. Les groupes sont définis par l’égalité exacte des SHA-256 ; un conflit de classes au sein d’un groupe provoque un échec. Un unique représentant est conservé pour chaque contenu.

Les cibles sont des tiers par classe, arrondis par la méthode des plus forts restes. En cas d’égalité, les unités restantes sont attribuées à `train`, puis `validation`, puis `test`. Une programmation dynamique satisfait exactement ces cibles et minimise d’abord le nombre de groupes affectés hors de toutes leurs partitions d’origine. Une somme de rangs SHA-256 dépendant de la graine départage ensuite les solutions. L’ordre des entrées n’influence pas le résultat.

Le représentant est choisi de préférence parmi les membres dont la partition officielle correspond à la partition expérimentale retenue ; les égalités sont départagées par un rang SHA-256 du chemin et de la graine. Les départages utilisent les huit premiers octets du SHA-256, interprétés comme un entier non signé en ordre big endian. Les champs sont encodés en UTF-8 et séparés par un octet nul.

## Effectifs réels

- `banded` : entraînement 40, validation 40, test 40 ; total 120.
- `chequered` : entraînement 40, validation 40, test 40 ; total 120.
- `dotted` : entraînement 35, validation 35, test 34 ; total 104.
- `fibrous` : entraînement 40, validation 40, test 40 ; total 120.
- `knitted` : entraînement 40, validation 40, test 40 ; total 120.
- `woven` : entraînement 40, validation 40, test 40 ; total 120.
- `cracked` : entraînement 40, validation 40, test 40 ; total 120.
- `striped` : entraînement 40, validation 40, test 40 ; total 120.

Total : entraînement 315, validation 315, test 314 ; **944 images uniques**.

La classe `dotted` ne possède que 104 contenus uniques, contre 120 pour chacune des sept autres classes. L’équilibre entre classes ne peut donc pas être parfait sans supprimer d’autres contenus ou créer des observations artificielles. Ces options ne sont pas appliquées. Les effectifs par partition diffèrent au maximum d’une image pour chaque classe.

## Traçabilité par rapport aux partitions officielles

Le nouveau manifeste écarte 16 références redondantes. Nombre de représentants conservés dont la partition expérimentale diffère de leur partition officielle : **0**. Il s’agit d’affectations logiques ; aucun déplacement physique n’a lieu.

Le JSON fournit tous les membres, leurs partitions officielles, le représentant retenu, la partition expérimentale et les chemins écartés pour chacune des paires ci-dessous. Un membre écarté n’appartient à aucune partition expérimentale. Cela distingue l’exclusion d’une référence d’une réaffectation du représentant.

- `dotted/dotted_0173.jpg` (validation); `dotted/dotted_0206.jpg` (test) → `dotted/dotted_0173.jpg` dans `validation`.
- `dotted/dotted_0165.jpg` (validation); `dotted/dotted_0198.jpg` (train) → `dotted/dotted_0165.jpg` dans `validation`.
- `dotted/dotted_0175.jpg` (train); `dotted/dotted_0208.jpg` (train) → `dotted/dotted_0208.jpg` dans `train`.
- `dotted/dotted_0136.jpg` (test); `dotted/dotted_0149.jpg` (validation) → `dotted/dotted_0136.jpg` dans `test`.
- `dotted/dotted_0174.jpg` (test); `dotted/dotted_0207.jpg` (test) → `dotted/dotted_0207.jpg` dans `test`.
- `dotted/dotted_0154.jpg` (test); `dotted/dotted_0185.jpg` (test) → `dotted/dotted_0185.jpg` dans `test`.
- `dotted/dotted_0146.jpg` (train); `dotted/dotted_0171.jpg` (validation) → `dotted/dotted_0146.jpg` dans `train`.
- `dotted/dotted_0151.jpg` (validation); `dotted/dotted_0182.jpg` (validation) → `dotted/dotted_0151.jpg` dans `validation`.
- `dotted/dotted_0125.jpg` (validation); `dotted/dotted_0134.jpg` (validation) → `dotted/dotted_0125.jpg` dans `validation`.
- `dotted/dotted_0001.jpg` (test); `dotted/dotted_0203.jpg` (test) → `dotted/dotted_0203.jpg` dans `test`.
- `dotted/dotted_0163.jpg` (train); `dotted/dotted_0196.jpg` (train) → `dotted/dotted_0163.jpg` dans `train`.
- `dotted/dotted_0133.jpg` (test); `dotted/dotted_0143.jpg` (train) → `dotted/dotted_0133.jpg` dans `test`.
- `dotted/dotted_0166.jpg` (validation); `dotted/dotted_0199.jpg` (test) → `dotted/dotted_0166.jpg` dans `validation`.
- `dotted/dotted_0130.jpg` (train); `dotted/dotted_0140.jpg` (train) → `dotted/dotted_0140.jpg` dans `train`.
- `dotted/dotted_0156.jpg` (validation); `dotted/dotted_0188.jpg` (test) → `dotted/dotted_0188.jpg` dans `test`.
- `dotted/dotted_0155.jpg` (validation); `dotted/dotted_0186.jpg` (test) → `dotted/dotted_0155.jpg` dans `validation`.

## Fichiers et reproduction

- [Manifeste expérimental](../data/metadata/dtd_split1_clean_manifest.csv).
- [Rapport d’intégrité et traçabilité complète](../data/metadata/dtd_split1_clean_integrity.json).
- [Script de génération et de vérification](../scripts/create_leakage_free_splits.py).

Le CSV utilise des chemins relatifs à la racine du dépôt, une classe, `experimental_split`, `sha256`, les dimensions natives, `official_split` du représentant et `group_official_splits` pour les origines de son groupe. Les images restent sous `data/raw/dtd/images/`.

```powershell
# Création uniquement si les trois sorties sont absentes
python scripts/create_leakage_free_splits.py --seed 42
# Vérification complète sans modifier les sorties existantes
python scripts/create_leakage_free_splits.py --verify --seed 42
python -m unittest discover -s tests -v
```

Aucune dépendance n’est installée : la bibliothèque standard et l’installation existante de Pillow suffisent. Le script refuse d’écraser les sorties et contrôle les empreintes des métadonnées officielles, du script de préparation et des 30 fichiers de partitions avant et après l’opération. La vérification régénère le manifeste depuis les sources, recalcule les SHA-256 et relit les images. Elle compare aussi les trois sorties à leur contenu attendu.

Empreinte SHA-256 du manifeste : `06255becaaca7e0407cd5b2ecc4aa6d2ec1f4b2a3fd0a7fa670fef1701de89a5`.

## Contrôles d’intégrité et limites scientifiques

Les contrôles automatiques imposent zéro empreinte partagée entre partitions expérimentales, zéro image identique comptée plusieurs fois, la présence et la lisibilité des images, des classes connues, les cibles par classe et une reproduction octet par octet à partir d’entrées inversées. Le JSON contient les résultats détaillés. Les tests unitaires couvrent aussi les entrées invalides et les cas de réaffectation nécessaires.

L’absence de fuite de données (Data Leakage) est établie uniquement pour les contenus identiques octet par octet. Les copies réencodées, les quasi-doublons et les sources physiques communes ne sont pas détectés : une indépendance visuelle ou sémantique générale n’est pas démontrée. Les partitions officielles restent inchangées et demeurent historiquement concernées par les huit paires inter-partitions.

Cette séparation expérimentale dérivée ne doit pas être présentée comme le protocole officiel DTD complet. DTD décrit des attributs perceptifs, et non des identités de matériaux physiques. La graine et les partitions doivent être figées avant tout choix de caractéristiques ou de modèle ; le test reste réservé à l’évaluation finale. Aucun calcul GLCM, descripteur de Haralick ou entraînement de modèle n’a été réalisé.
