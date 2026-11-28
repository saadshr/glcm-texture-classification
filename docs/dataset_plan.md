# Plan de préparation du jeu de données DTD

## Résultat actuel : préparation bloquée par des contenus dupliqués dans les données officielles

L’archive officielle a été téléchargée et extraite sans modifier les images ni les annotations. Les 5,640 images ont été décodées avec succès et chaque fichier extrait correspondait octet par octet à son entrée dans l’archive. Le partitionnement officiel sélectionné contient exactement 960 chemins distincts : 120 par catégorie retenue, avec 40 chemins d’entraînement, 40 de validation et 40 de test par catégorie, soit 320 par partition.

Cependant, ces 960 chemins ne correspondent qu’à **944 empreintes SHA-256 de fichiers distinctes**. Il existe **16 paires identiques octet par octet**, toutes dans `dotted` : huit paires se trouvent au sein d’une même partition et **huit paires sont réparties entre des partitions différentes**. Par exemple, `dotted/dotted_0143.jpg` appartient à l’entraînement et possède les mêmes octets que l’image de test `dotted/dotted_0133.jpg`.

Des partitions disjointes par leurs chemins ne sont donc pas disjointes par leur contenu. Pour cette sélection, il est impossible de conserver tous les membres du partitionnement officiel 1 (Split) tout en interdisant la répétition d’un même contenu d’image entre partitions. Aucun fichier n’a été supprimé ni réaffecté. Un `dtd_split1_manifest.csv` exploitable pour l’expérimentation n’est délibérément **pas créé**.

À la place, `data/metadata/dtd_split1_official_audit.csv` consigne les 960 entrées officielles, leurs dimensions d’origine, leurs étiquettes et leur appartenance aux partitions, uniquement à des fins d’inspection. **Ne pas utiliser ce CSV d’audit comme manifeste d’entraînement.** `data/metadata/dtd_split1_integrity.json` consigne toutes les paires dupliquées, les effectifs mesurés, les empreintes et l’état bloqué. Toute modification de la politique de données exige une décision explicite : exclure les observations dupliquées réduit les effectifs demandés, tandis que conserver le partitionnement officiel complet maintient une fuite de données (Data Leakage) par contenu. Aucune de ces modifications n’est appliquée implicitement.

Résultats locaux mesurés le 28 novembre 2026 :

- Archive téléchargée : 625,239,812 octets (596.28 MiB).
- Contenu des fichiers ordinaires extraits : 633,496,239 octets (604.15 MiB), répartis dans 5,673 fichiers. Il s’agit de la taille logique du contenu, et non de l’espace alloué par le système de fichiers.
- SHA-256 de l’archive : `e42855a52a4950a3b59612834602aa253914755c95b0cff9ead6d07395f8e205` (calculé localement).
- Largeurs des images sélectionnées : de 300 à 900 pixels ; hauteurs : de 300 à 778 pixels. Certaines dimensions mesurées dépassent la limite supérieure de 640 pixels annoncée sur le site. Les dimensions sont mesurées sur les originaux inchangés et ne sont pas ramenées aux valeurs de la description.
- Les 30 fichiers officiels d’annotation des partitions sont préservés. Les 5,640 JPEG ont été intégralement décodés avec succès ; aucune image illisible n’a été détectée.

Le transfert a subi une réinitialisation de connexion, puis a repris à partir du fichier partiel. Le fichier complet correspondait à la valeur Content-Length du serveur et a passé les contrôles d’intégrité gzip. Une première validation s’est arrêtée au premier doublon ; le validateur final consigne l’audit complet des doublons et refuse de déclarer le jeu prêt pour l’expérimentation.

## Périmètre et interprétation scientifique

Cette expérience utilise le Describable Textures Dataset (DTD), version R1.0.1, fourni par [Oxford VGG](https://www.robots.ox.ac.uk/~vgg/data/dtd/). DTD décrit des attributs perceptifs de texture dans des images naturelles. Ce n’est pas un jeu de données d’identification des matériaux physiques : une prédiction `woven` ou `striped` ne doit pas être présentée comme l’identification d’un matériau tel que le tissu ou le métal.

La source décrit 5,640 images réparties en 47 catégories, à raison de 120 images par catégorie, ainsi que dix partitionnements prédéfinis en ensembles d’entraînement, de validation et de test. La taille des images varie ; la source annonce des dimensions comprises entre 300 et 640 pixels. Les dimensions réelles de la sélection sont mesurées pendant la validation et consignées dans le rapport d’intégrité.

La publication associée est M. Cimpoi, S. Maji, I. Kokkinos, S. Mohamed et A. Vedaldi, *Describing Textures in the Wild*, CVPR 2014. Citer ce travail lors de la présentation d’expériences utilisant DTD.

## Source officielle et acquisition

- Site du jeu de données : <https://www.robots.ox.ac.uk/~vgg/data/dtd/>
- Archive : <https://www.robots.ox.ac.uk/~vgg/data/dtd/download/dtd-r1.0.1.tar.gz>
- README officiel : <https://www.robots.ox.ac.uk/~vgg/data/dtd/download/README.txt>
- L’URL de l’archive redirige vers `https://thor.robots.ox.ac.uk/dtd/dtd-r1.0.1.tar.gz`, un autre serveur d’Oxford. Aucun miroir non officiel n’est utilisé.

Le site met le jeu de données à disposition à des fins de recherche. La licence logicielle du dépôt n’accorde aucun droit sur les images sources. Préserver la documentation d’origine et consulter les responsables du jeu de données avant tout usage dépassant le périmètre de recherche indiqué ; ce projet ne revendique aucune licence supplémentaire sur les images.

L’archive est conservée localement sous `data/downloads/`. Sa taille mesurée en octets et son empreinte SHA-256 calculée localement sont consignées dans `data/metadata/dtd_split1_integrity.json`. Cette empreinte permettra une comparaison ultérieure octet par octet ; il ne s’agit pas d’une somme de contrôle publiée indépendamment par Oxford.

## Catégories sélectionnées et politique de partitionnement

Les catégories demandées sont `banded`, `chequered`, `dotted`, `fibrous`, `knitted`, `woven`, `cracked` et `striped`. L’étiquette de classe correspond à l’attribut principal encodé dans le répertoire parent de l’image. Les attributs conjoints sont conservés dans les annotations brutes, mais ne servent pas de cibles multi-étiquettes (Multilabel Targets) dans cette expérience.

Seuls les fichiers de partition officiels `labels/train1.txt`, `labels/val1.txt` et `labels/test1.txt` déterminent l’appartenance aux ensembles. Filtrer ces fichiers selon les huit noms de catégories. Ne pas mélanger les observations, effectuer de partitionnement aléatoire, déplacer des observations entre partitions ni combiner des listes issues d’identifiants de partitionnement différents. Les autres fichiers officiels restent dans l’extraction brute pour assurer la traçabilité de la provenance.

Les effectifs attendus, imposés par validation plutôt que supposés, sont les suivants :

- Huit catégories, 120 images par catégorie, 960 images sélectionnées au total.
- Pour chaque catégorie : 40 images d’entraînement, 40 de validation et 40 de test.
- Toutes catégories confondues : 320 images d’entraînement, 320 de validation et 320 de test.

Le manifeste utilise les étiquettes de partition `train`, `validation` et `test`. Elles correspondent exactement à `train1.txt`, `val1.txt` et `test1.txt`, respectivement.

## Stockage et spécification du manifeste

Conserver la structure complète de l’archive d’origine sous `data/raw/dtd/`, notamment `images/`, `labels/`, `imdb/` et tous les fichiers fournis avec la distribution. Ne pas créer de répertoires d’images distincts pour l’entraînement, la validation et le test. Le manifeste définit le sous-ensemble : ses lignes référencent les fichiers d’origine sans les dupliquer.

Le fichier prévu `data/metadata/dtd_split1_manifest.csv` est un CSV UTF-8 comportant les colonnes suivantes. Lors de l’exécution actuellement bloquée, seul `dtd_split1_official_audit.csv` est écrit selon ce schéma :

- `relative_image_path` : chemin utilisant des barres obliques, relatif à la racine du dépôt ; par exemple `data/raw/dtd/images/banded/banded_0001.jpg` (nom de fichier illustratif).
- `class_label` : l’un des huit noms de catégories sélectionnées.
- `split` : `train`, `validation` ou `test`.
- `width` : largeur de l’image d’origine décodée, en pixels.
- `height` : hauteur de l’image d’origine décodée, en pixels.

Les lignes suivent l’ordre entraînement, validation, puis test ; dans chaque partition, les chemins sont triés lexicographiquement. La préparation ne réalise aucun redimensionnement, aucune recompression, aucune conversion de couleur, aucune extraction de caractéristiques (Feature Extraction) ni aucune augmentation de données (Data Augmentation).

## Protocole d’intégrité et de reproductibilité

L’implémentation se trouve dans `scripts/prepare_dtd.py`. Elle utilise la bibliothèque standard de Python et une installation de Pillow déjà disponible ; elle n’installe aucun paquet.

Avant d’écrire un manifeste exploitable, le script doit :

1. Lire le flux gzip jusqu’à sa fin (End of File, EOF) pour vérifier son CRC et le champ de longueur final.
2. Rejeter les chemins dangereux, les liens contenus dans l’archive, les types d’entrées non pris en charge et les chemins d’archive dupliqués.
3. Vérifier l’espace nécessaire à l’extraction et refuser d’écraser un `data/raw/dtd/` existant lorsqu’une extraction est demandée.
4. Comparer la taille et le SHA-256 de chaque fichier extrait à ceux de l’entrée correspondante dans l’archive.
5. Vérifier et décoder intégralement les 5,640 images JPEG en relevant leurs dimensions d’origine.
6. Vérifier que le jeu complet comporte 47 catégories de 120 images chacune.
7. Vérifier que le partitionnement complet 1 contient 1,880 entrées par partition et 40 images par catégorie dans chaque partition.
8. Rejeter les chemins d’annotation dupliqués et tout chevauchement entre paires de partitions ; exiger que l’union des partitions corresponde à l’ensemble complet des images.
9. Exiger que l’union sélectionnée corresponde à toutes les images d’origine des huit répertoires de catégories, avec les effectifs attendus par catégorie et par partition.
10. Auditer les contenus de fichiers exactement dupliqués à l’aide de SHA-256. Bloquer la création d’un manifeste exploitable si un contenu identique apparaît dans plusieurs partitions et consigner tous les groupes de doublons, y compris les paires internes à une partition.
11. Confirmer que les 30 fichiers officiels d’annotation d’entraînement, de validation et de test sont préservés.
12. Écrire les métadonnées en création exclusive. En cas de contenu dupliqué entre partitions, écrire uniquement un CSV d’audit de l’appartenance officielle et un rapport d’intégrité signalant le blocage, puis terminer avec le code 2. Sinon, écrire le manifeste et le JSON d’intégrité. Ne jamais remplacer de métadonnées existantes.

Le JSON d’intégrité consigne les empreintes de l’archive et du CSV de métadonnées, celles des annotations de partitionnement, les tailles en octets, les effectifs par catégorie et par partition, les plages de dimensions mesurées, les groupes de doublons, les versions logicielles et l’horodatage de validation. L’ordre du CSV est déterministe ; l’horodatage de validation est volontairement propre à chaque exécution.

Pour une reproduction dans un environnement vierge, suivre [data/README.md](../data/README.md). Les données brutes existantes peuvent être revalidées sans `--extract` si les chemins de sortie des métadonnées n’existent pas encore. Pour comparer une seconde préparation aux métadonnées existantes, utiliser une copie de travail Git distincte (Checkout) et comparer les SHA-256 des CSV. Ne pas supprimer de fichiers existants uniquement pour relancer la préparation. Si une exécution échoue, examiner son exception et ses éventuelles sorties partielles avant de poursuivre ; ne jamais considérer une extraction partielle ou un audit bloqué comme exploitable pour l’expérimentation.

## Cadre des expériences futures et limites

- Utiliser les données d’entraînement pour ajuster les prétraitements appris et les modèles. Utiliser les données de validation pour sélectionner les configurations, en conservant le jeu de test intact jusqu’à l’évaluation finale.
- Ce sous-ensemble de huit catégories utilisant le partitionnement 1 ne constitue pas le protocole de référence DTD complet (Benchmark), qui porte sur 47 catégories et dix partitionnements. Les résultats doivent être présentés comme tels et ne doivent pas être assimilés directement au protocole de référence publié.
- L’équilibrage des catégories ne supprime pas les variations d’éclairage, de point de vue, de résolution, de couleur, d’échelle ou d’arrière-plan. Les dimensions natives sont conservées en vue d’une politique de prétraitement explicite ultérieure.
- Plusieurs attributs peuvent coexister dans une image. Un classifieur à étiquette principale unique simplifie cette structure d’annotation plus riche.
- Les empreintes exactes de fichiers détectent les doublons identiques octet par octet, mais pas les images visuellement proches ou réencodées. La conservation des partitions officielles ne prouve pas l’indépendance des sources physiques et n’élimine pas la fuite liée aux quasi-doublons (Near-Duplicates).
- Aucune affirmation n’est faite selon laquelle les étiquettes de catégories identifieraient le matériau physique sous-jacent.
- La préparation du jeu de données ne produit aucune matrice de cooccurrence des niveaux de gris (Gray-Level Co-occurrence Matrix, GLCM), aucun descripteur de Haralick, aucun modèle entraîné, aucun score de performance et aucune interface.

Le README racine du projet est le document de conception antérieur. Ce plan et le rapport d’intégrité mesuré précisent la sélection DTD actuelle et le protocole de préparation.
