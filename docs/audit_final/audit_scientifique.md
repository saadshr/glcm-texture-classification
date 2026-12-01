# Audit scientifique final — phase 10A

## Conclusion et périmètre

Le projet réalise une **classification de textures d'images numériques par matrices de cooccurrence**, conformément au sujet « Classification d'images numériques en utilisant les matrices de cooccurrence ». Il ne classe pas des sols et ne démontre pas l'identification de matériaux physiques. Les huit labels DTD décrivent des attributs perceptifs. La représentation et les protocoles sont explicites et les résultats négatifs sont conservés. Les performances restent modérées ; aucune nouvelle expérience n'est nécessaire pour les présenter honnêtement.

L'audit repose sur le code de `main` au merge `d8b3124a844157d5ca5edb357654d31a2a8737f5`, les manifestes et les JSON existants. Les [preuves automatisées](preuves_audit.json) lient les sources à leurs empreintes. Les [résultats comparés en CSV](comparaison_resultats_historiques.csv) sont des **transcriptions des indicateurs publiés**, pas des métriques recalculées. Une vérification finale par les étudiants reste requise avant tout dépôt universitaire.

## 1. Dataset et indépendance des observations

DTD R1.0.1 provient d'[Oxford VGG](https://www.robots.ox.ac.uk/~vgg/data/dtd/), qui fournit 5 640 images, 47 catégories et dix découpages. La source annonce 120 images par classe. Ces indications sont cohérentes avec l'audit local historique ; le présent audit ne redécode pas DTD.

La sélection officielle du split 1 contient 960 chemins : `banded`, `chequered`, `dotted`, `fibrous`, `knitted`, `woven`, `cracked`, `striped`, avec 40/40/40 par catégorie. Le rapport [d'intégrité officiel](../../data/metadata/dtd_split1_integrity.json) décrit 16 groupes de deux fichiers exactement identiques, tous dans `dotted`, dont huit traversent les partitions officielles. Les 960 chemins ne doivent donc jamais être décrits comme 960 contenus indépendants sans fuite.

Le [manifeste expérimental](../../data/metadata/dtd_split1_clean_manifest.csv) contient 944 chemins et 944 SHA-256 différents. Ses ensembles de SHA-256 sont disjoints entre **315 Train, 315 Validation et 314 Test**. `dotted` conserve 35/35/34 ; chacune des sept autres classes conserve 40/40/40. Les effectifs sont revérifiés depuis les métadonnées ; le rapport propre et les 30 annotations ont des empreintes conformes. Aucune image Test n'est rouverte ni hachée pendant cet audit.

Le script de nettoyage groupe les contenus exacts, alloue un représentant par groupe par programmation dynamique et privilégie l'équilibre puis la conservation des origines officielles, avec départage SHA-256 dépendant de la graine 42. Les partitions officielles ne sont jamais réécrites. Le rapport constate **16 références exclues, zéro réaffectation du représentant retenu** : ce n'est pas une nouvelle redistribution aléatoire de tous les exemples. La garantie porte sur les octets identiques, pas sur les quasi-doublons, les scènes ou les matériaux communs. Une image réencodée peut conserver son contenu visuel avec un autre SHA-256.

Les dimensions historiques mesurées s'étendent jusqu'à 900 pixels en largeur et 778 en hauteur, au-delà des 640 annoncés dans la présentation du dataset. Ce décalage est déjà documenté : il faut conserver les mesures locales, sans redimensionner les originaux pour faire correspondre la description publique.

## 2. Prétraitement réellement effectué

`load_image` lit les octets puis utilise `cv2.imdecode(IMREAD_COLOR | IMREAD_IGNORE_ORIENTATION)`. La sortie est BGR `uint8`, à trois canaux ; alpha ignoré, pas de rotation EXIF, redimensionnement ou filtre de netteté. `to_grayscale` appelle `cv2.cvtColor` avec BGR par défaut et RGB uniquement si demandé explicitement. Le RGB sert notamment à l'affichage.

La relation pédagogique est `gris ≈ 0,299 R + 0,587 V + 0,114 B`, avec arrondis 8 bits OpenCV. La quantification est exactement `I_quantized = I_gray // 16`, à seuils fixes, sans adaptation à l'étendue de l'image. Les niveaux sont 0–15 ; il n'est pas garanti que chaque image utilise les seize niveaux.

Le passage de trois canaux à un scalaire et la quantification sont des applications plusieurs-vers-un : une perte d'information est mathématiquement établie. **Aucune ablation ne mesure leur impact sur les erreurs de classification.** Il serait incorrect d'en déduire qu'ils expliquent un pourcentage précis de la baisse de performance ou qu'un autre réglage améliorerait nécessairement l'accuracy.

## 3. Construction des GLCM

Les paramètres de `compute_glcm` sont seize niveaux, distances 1/2/3 et angles 0/45/90/135°, avec `symmetric=True`, `normed=True`. Le résultat est `(16,16,3,4)`. Chaque case associe un niveau de référence i et un niveau voisin j, d'où 16 × 16, indépendamment de la largeur ou hauteur de l'image.

Les décalages sont les arrondis entiers de `(d sin θ, d cos θ)`, avec les lignes vers le bas et colonnes vers la droite. Les paires hors image sont ignorées, sans remplissage. Pour un décalage valide `(dr, dc)`, le nombre de couples orientés est `(H−|dr|)(W−|dc|)`. Les images de taille inférieure à 4 × 4 sont rejetées pour éviter des configurations vides à d=3.

Le comptage orienté C ne doit pas être confondu avec S = C + Cᵀ. La symétrisation double aussi la diagonale et la somme des effectifs. La normalisation divise **chaque** matrice par sa propre somme, pas le tenseur entier. La symétrie i/j n'apporte pas une invariance par rotation au vecteur concaténé.

Les distances nominales 1 et 2 ont le même décalage `(1,1)` à 45° et `(1,−1)` à 135°. Les douze configurations ne correspondent donc qu'à dix décalages différents ; les douze descripteurs dupliqués par ces deux configurations sont une redondance structurelle établie.

Le choix de seize niveaux réduit les cases d'une matrice de 65 536 à 256 par rapport à 256 niveaux. Les petites distances explorent des voisinages courts et les quatre orientations échantillonnent la directionnalité. Cela justifie un compromis pédagogique et numérique, **pas un optimum expérimental** : aucune recherche systématique de niveaux ou d'échelles n'a été réalisée.

### Exemple indépendant 4 × 4

[L'exemple et toutes ses matrices](exemple_4x4.json) sont nouveaux, synthétiques et déterministes. Le gris contient les valeurs 8, 24, 40 et 56 ; après division entière, les niveaux occupés sont 0, 1, 2 et 3 dans un espace de seize niveaux. À d=1, 0°, C compte 12 paires, S totalise 24 et P somme à 1. Les douze matrices orientées sont comparées à une boucle de comptage indépendante ; symétrie et normalisation sont ensuite vérifiées. Ce calcul n'utilise aucune observation DTD et ne produit aucun résultat ML.

## 4. Six descripteurs et signature

Pour une matrice normalisée P, définir `p_x(i)=Σ_j P(i,j)`, `p_y(j)=Σ_i P(i,j)`, les moyennes `μ_x`, `μ_y` et leurs écarts-types `σ_x`, `σ_y`.

- **ASM — second moment angulaire (Angular Second Moment)** : `Σ P(i,j)²`. Concentration des probabilités ; Energy serait sa racine carrée et n'est pas l'un des six descripteurs exportés.
- **Contraste (Contrast)** : `Σ (i−j)² P(i,j)`. Poids des écarts entre niveaux voisins.
- **Corrélation (Correlation)** : `Σ (i−μ_x)(j−μ_y)P(i,j)/(σ_x σ_y)`. Le code retourne 0,0 si une marge est constante, même si la formule est alors indéfinie. C'est une convention, pas une mesure de dépendance nulle démontrée.
- **Variance (Variance)** : `Σ (i−μ_x)²P(i,j)`, convention marginale des lignes. Ce n'est ni la variance des coefficients de P ni une variance spatiale des positions.
- **IDM — moment inverse des différences (Inverse Difference Moment)** : `Σ P(i,j)/(1+(i−j)²)`. Contribution renforcée près de la diagonale.
- **Entropie (Entropy)** : `−Σ_{P>0} P(i,j) log₂ P(i,j)`, en bits ; les zéros ne passent pas dans le logarithme.

L'implémentation NumPy refuse valeurs négatives, booléens, complexes, NaN/Inf et matrices non normalisées. Tolérance de somme : `1e-8`, sans renormalisation silencieuse. La séparation des racines carrées réduit le risque de sous-débordement de la corrélation. Les matrices diagonale et uniforme 2 × 2 sont vérifiées analytiquement, en complément de l'exemple 4 × 4.

Chaque image produit `(3,4,6)`, aplati en ordre C : **distance, puis angle, puis ASM/contraste/corrélation/variance/IDM/entropie**. [L'ordre des 72 noms](ordre_72_caracteristiques.csv) commence par `asm_d1_a0` et se termine par `entropy_d3_a135`. Le CSV source contient quatre métadonnées puis 72 nombres ; `image_path`, `sha256`, `label` et `partition` ne sont jamais des entrées du classifieur. L'audit vérifie son empreinte globale historique sans convertir les lignes Test.

### Dépendance algébrique à distinguer des colonnes dupliquées

Pour une GLCM symétrique exactement normalisée, les deux marges ont même moyenne et même variance. En développant `E[(X−Y)²]`, on obtient **`contraste = 2 × variance × (1 − corrélation)`** lorsque la variance est non nulle. Si elle est nulle, le contraste est nul et la convention de corrélation à zéro conserve cette égalité. Les arrondis numériques doivent être pris en compte.

Il existe donc une dépendance **non linéaire** entre trois descripteurs d'une même configuration, en plus des douze colonnes dupliquées par les déplacements. Ce constat découle des formules, pas d'une nouvelle expérience sur DTD ; il est aussi vérifié sur les douze matrices synthétiques de l'exemple. Un graphe de Pearson peut ne pas représenter cette dépendance par une corrélation linéaire forte. Elle ne justifie aucune suppression automatique : fournir une transformation non linéaire redondante peut encore modifier la géométrie utile au classifieur, et son effet prédictif n'est pas isolé par les résultats existants.

## 5. Référence à huit classes — phase 06

Le protocole compare 12 SVM RBF et six forêts sur la seule Validation, après ajustement sur les 315 Train. Il n'utilise **pas de CV en phase 06**. Le SVM est un Pipeline `StandardScaler → SVC`, la forêt n'a pas de scaler. La graine vaut 42. Le critère principal est le F1 macro, puis l'exactitude équilibrée et l'identifiant de candidat.

Le SVM retenu utilise `C=100`, `gamma=0.01`, `probability=False`. La meilleure forêt a 200 arbres, profondeur 12 et feuille minimale 2. Sur Validation, SVM : exactitude 51,43 %, F1 macro 51,05 % ; forêt : exactitude 47,94 %, F1 macro 47,76 %. Ce sont des performances ayant servi à la sélection, donc optimistes comme estimation indépendante.

Le SVM seul reçoit l'unique évaluation Test historique : **53,50 % d'exactitude, 52,91 % de F1 macro**, 168/314 observations correctes. Aucun score Test Random Forest n'existe. La précision macro 53,93 %, le rappel macro et l'exactitude équilibrée 53,44 % proviennent du même JSON ; aucun indicateur n'est recalculé ici. Les labels des lignes/colonnes de la confusion viennent du rapport, pas de l'ordre alphabétique des classes du pickle.

La matrice historique montre notamment `banded → chequered` dans 12 cas, `chequered → banded` dans cinq cas, `cracked → fibrous` dans dix cas et `fibrous → cracked` dans huit cas. `woven` est prédit `knitted` sept fois et `cracked` sept fois. Le rapport par classe donne un rappel de 80 % pour `knitted`, contre 32,5 % pour `woven`. **Le chevauchement perceptif est une explication plausible, pas une causalité mesurée par ces seuls effectifs.** Les annotations originales ne sont ni corrigées ni relabellisées à partir des erreurs.

## 6. Sélection de caractéristiques — phase 07

Les quatre expériences partagent quinze plis externes stratifiés Train (5 × 3, graine 42), avec 252 observations d'ajustement et 63 réservées par pli. Tous les StandardScaler et sélecteurs sont ajustés dans leur apprentissage. Le SVM conserve les paramètres historiques.

- **A, 72 colonnes** : F1 macro moyen **51,22 ± 5,65 %**.
- **B, 60 colonnes** : **53,02 ± 3,72 %**. Retire les six noms `*_d2_a45` et les six `*_d2_a135`, conservant d=1. L'égalité empirique historique porte sur Train + Validation (630 lignes), pas Test. Les noms exacts sont dans `train_cv.json/structural_removed`.
- **C, 13–18 colonnes selon le pli** : **49,78 ± 5,16 %**. Composantes connexes du graphe `|Pearson r| ≥ 0,95`, puis variance brute maximale, départage lexical. Une chaîne A–B–C n'implique pas que A et C soient fortement corrélés. Le choix par variance dépend des unités : les six familles n'ont pas des échelles comparables. C'est une limite de la règle imposée, pas la preuve de la cause de son résultat inférieur.
- **D, K choisi entre 10/20/30/40/50/60** : **52,20 ± 6,81 %**, K effectivement retenu 20–60. Information mutuelle univariée, graine 42, sélection par F1 macro en CV interne stratifiée à trois plis ; aucune sélection sur le pli externe réservé.

Les dispersions sont des écarts-types d'échantillon (`ddof=1`) de plis dépendants, pas des intervalles de confiance ni un test de supériorité. Le détail des colonnes de C et D doit être cité **par pli** ; il n'existe pas de liste universelle unique. La sélection C descriptive sur Train complet retient 17 colonnes ; elle ne remplace pas les sélections par pli. Treize variables de D sont retenues dans 15/15 plis, dont les deux entropies identiques à 135° : une bonne association univariée n'élimine pas automatiquement les doublons.

B est retenu sur Train, puis ajusté sur 315 Train. Le contrôle Validation publié donne **50,48 % d'exactitude et 49,92 % de F1 macro**, sans confirmation du gain par rapport à la référence. Retirer des colonnes dupliquées modifie leur poids dans la distance euclidienne standardisée et donc le noyau RBF à gamma fixe ; compacité et prédiction sont des objectifs distincts. Aucune nouvelle optimisation ne permet d'isoler ici l'effet de gamma. Le résultat négatif reste intégralement conservé.

## 7. Expérience complémentaire à quatre classes — phase 08

Le classement est fondé exclusivement sur les prédictions hors pli (Out-of-Fold, OOF) du SVM huit classes sur Train. La règle préalable maximise `F1 moyen − 0,5 × écart-type`, puis applique les départages documentés. Les classes retenues sont **knitted, cracked, striped, fibrous**. La stabilité pénalise `banded` davantage que `fibrous` ; ce n'est pas simplement le tri du F1 moyen brut ni une sélection selon Validation.

Les 72 caractéristiques originales et les labels restent inchangés. Chaque classe retenue a 40 Train et 40 Validation, soit **160 / 160**. Les deux modèles utilisent les mêmes cinq plis stratifiés ; SVM `C=100`, `gamma=0.01` avec scaler interne, forêt 200 arbres, profondeur sans limite et feuille minimale 1. Aucun tuning n'est ajouté.

Résultats historiques Train CV : SVM **66,88 ± 3,56 % d'exactitude**, F1 macro **66,74 ± 4,00 %** ; forêt **59,38 ± 9,38 %**, F1 macro **59,17 ± 8,69 %**. La CV est conditionnelle à une sélection des classes déjà effectuée sur Train ; elle n'est pas une évaluation externe de toute la procédure.

Le contrôle secondaire Validation du SVM : **62,50 % d'exactitude, 64,61 % de précision macro, 62,50 % de rappel macro, 62,86 % de F1 macro et 62,50 % d'exactitude équilibrée**, **100/160** correctes. Le seuil strictement supérieur à 70 % n'est pas atteint. La forêt n'a pas de mesure Validation publiée pour ce protocole. Aucun nouveau score Test ne doit être présenté.

Cette tâche est plus restreinte, avec classes sélectionnées pour leur reconnaissance sur Train. Les 62,50 % Validation ne prouvent pas une amélioration équivalente des 53,50 % Test à huit classes. Validation a déjà été utilisée dans les phases précédentes ; elle reste un contrôle de développement. Les paramètres SVM proviennent aussi de cette histoire de sélection. La référence huit classes demeure principale.

## 8. Registre des limites par niveau de preuve

### Directement mesuré ou enregistré

Performances et confusions publiées, effectifs réduits, seize doublons exacts initiaux, douze colonnes structurellement dupliquées, absence de gain confirmé pour B sur Validation et seuil quatre classes non atteint. Les empreintes et marqueurs établissent la traçabilité locale, sans remplacer une signature d'un tiers.

### Mathématiquement établi par la représentation

Perte de chrominance, regroupement de seize intensités 8 bits par niveau quantifié, résumé global des relations locales, pas de codage des positions absolues des motifs dans la GLCM, sensibilité de la concaténation aux orientations, décalages diagonaux dupliqués, dépendance non linéaire contraste/variance/corrélation et modification des distances RBF après retrait de colonnes. Ces propriétés n'indiquent pas leur coût d'accuracy sur DTD.

### Explications plausibles, non causalement mesurées

Éclairage, échelle variable sans résolution physique commune, chevauchement perceptif des classes, variabilité intra-classe et effectifs Train limités peuvent contribuer aux erreurs. Une GLCM normalisée n'est pas une normalisation d'éclairage et une distance en pixels n'est pas une distance physique. Les six statistiques peuvent perdre des informations utiles ; aucune part des erreurs ne leur est attribuable quantitativement avec les résultats disponibles.

### Hypothèses nécessitant d'autres expériences

Comparer quelques niveaux ou échelles, agréger des orientations, étudier des régions locales ou vérifier les quasi-doublons pourrait éclairer ces limites. Aucune de ces expériences n'est réalisée ni recommandée pour forcer un score pendant cet audit ; le Test historique est consommé. Aucune promesse d'amélioration n'est formulée.

## Références vérifiées et validation humaine

Les faits propres au projet sont rattachés aux chemins et fonctions dans [preuves_audit.json](preuves_audit.json). Les sources externes consultées sont la [page Oxford DTD](https://www.robots.ox.ac.uk/~vgg/data/dtd/) et la [documentation scikit-image 0.26 de graycomatrix](https://scikit-image.org/docs/0.26.x/api/skimage.feature.html#skimage.feature.graycomatrix). Le papier associé à DTD est *Describing Textures in the Wild*, Cimpoi et al., CVPR 2014, identifié sur la page officielle. Aucune exigence bibliographique ENSAM n'est inventée ; les étudiants devront confirmer la forme de citation exigée.
