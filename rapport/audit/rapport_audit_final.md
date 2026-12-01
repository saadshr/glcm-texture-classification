# Audit final du rapport ENSAM — classification de textures GLCM

## Conclusion et périmètre

Le rapport existant présente une méthodologie cohérente avec le programme et les résultats archivés. L'audit ne révèle pas d'erreur dans les valeurs numériques de ses tableaux. Les corrections portent sur les informations administratives nouvellement confirmées, la fidélité d'un exemple de pipeline, une précision terminologique, la description du parcours applicatif et la fiabilité de la compilation. Le contenu scientifique correct et l'identité du modèle ENSAM sont conservés.

La référence de départ est `main` au commit `3a9938e7188e8bf813641cc86b5c5180c895e3f2`, propre et synchronisé avec `origin/main` après fetch. Le contrôle a été effectué le 1er décembre 2026. Aucune branche ni PR n'est créée. Les données et résultats scientifiques sont en lecture seule. Cet audit n'ajoute aucune expérience de classification.

La validation de livraison — empreinte PDF, pagination, rendu et tests — est consignée dans [verification_livraison.json](../verification_livraison.json). La [liste de validation finale](liste_validation_finale.md) détaille les critères contrôlés. La présente validation technique ne remplace pas l'approbation du dépôt universitaire par les auteurs et l'encadrant.

## Informations administratives

- Auteurs, dans l'ordre fourni : **Saad Sahraoui**, **Hassna Aitiaz**.
- Encadrant : **Pr. Hammouch**, sans ajout de prénom.
- Jury : **Pr. Hammouch**, également encadrant, selon la confirmation explicite des étudiants. Aucun autre membre n'est ajouté.
- Établissement : **ENSAM Rabat**. Les logos et la mention de l'Université Mohammed V proviennent du modèle fourni.
- Filière : **INDIA — Ingénierie Numérique en Data Science, IA & Santé Digitale** ; le caractère `&` est échappé en LaTeX.
- Année universitaire : **2026–2027**.
- Intitulé officiel : **GLCM-Based Texture Classification**, accompagné d'un sous-titre scientifique français.
- Date de présentation, confirmée après l'audit initial par les étudiants : **jeudi 3 décembre 2026**. Aucun horaire ni aucune durée ne sont inventés ou exigés par cet audit.

La couverture, les métadonnées PDF, l'annexe administrative, le README et la provenance du modèle ont été alignés. Les remerciements restent soumis à la relecture des auteurs ; aucune contribution individuelle nouvelle n'est attribuée. Le guide institutionnel cité par le README du template n'est pas présent dans le dossier fourni : sa consultation n'est pas affirmée et des exigences supplémentaires ne sont pas supposées.

## Vérification scientifique : pixels, matrices et descripteurs

### Prétraitement

La référence est [preprocessing.py](../../glcm_texture/preprocessing.py). `load_image` lit les octets puis appelle `cv2.imdecode` avec `IMREAD_COLOR | IMREAD_IGNORE_ORIENTATION`. Le résultat est BGR sur huit bits, à trois canaux ; il n'y a ni redimensionnement ni rotation EXIF. Le canal alpha éventuel est ignoré. Les dimensions, tableaux vides et types incompatibles sont contrôlés.

`to_grayscale` choisit explicitement `COLOR_BGR2GRAY` ou `COLOR_RGB2GRAY`. Les coefficients 0,299 / 0,587 / 0,114 du rapport correspondent à la conversion OpenCV ; ils sont présentés comme une combinaison pondérée, sans assimilation à une mesure physique de luminance. Les arrondis entiers restent ceux d'OpenCV.

La quantification est exactement `gray // 16`, indépendante de l'étendue propre à chaque image. Les valeurs sont 0–15, sans obligation d'utiliser tous les niveaux. La taille spatiale ne change pas. Les exemples de chargement sont vérifiés par lecture et analyse syntaxique ; ils ne sont pas exécutés sur une image DTD pendant le recoupement documentaire.

### GLCM

[glcm.py](../../glcm_texture/glcm.py) appelle `graycomatrix` avec trois distances 1/2/3, quatre angles 0/45/90/135°, seize niveaux, `symmetric=True`, `normed=True`. La forme est `(16,16,3,4)`. Les lignes de l'image croissent vers le bas et seuls les voisins dans l'image sont comptés, sans remplissage. La limite minimale est 4×4 pour les déplacements configurés.

Le rapport distingue correctement le comptage orienté `C`, la symétrisation `C + C.T` et la normalisation de chaque matrice par sa propre somme. La diagonale est doublée elle aussi. Pour l'exemple synthétique 4×4 à d=1 et 0°, les totaux 12 puis 24 sont vérifiés et la matrice normalisée correspond à celle du package. Ces calculs ne concernent aucune image du dataset et ne produisent pas de score ML.

L'arrondi des décalages donne `(1,1)` aux distances nominales 1 et 2 à 45°, et `(1,-1)` aux mêmes distances à 135°. Douze configurations nominales ne donnent donc que dix déplacements distincts. Les six descripteurs associés à chacune des deux configurations dupliquées expliquent les douze colonnes candidates à la suppression. La phase 07 a contrôlé leur égalité sur Train+Validation uniquement ; l'audit ne prétend pas avoir vérifié numériquement les caractéristiques Test.

### Six descripteurs et vecteur

[features.py](../../glcm_texture/features.py) correspond aux six équations présentées : ASM, contraste, corrélation, variance marginale des lignes, IDM et entropie en bits. L'énergie, racine de l'ASM, n'est pas une septième sortie. L'entropie exclut les probabilités nulles du logarithme. Une marge constante conduit à la convention de corrélation 0,0 ; ce choix n'est pas présenté comme un quotient mathématiquement défini dans ce cas.

Les validations rejettent notamment valeurs non finies, négatives, supérieures à un, booléens et matrices non normalisées au-delà de la tolérance `1e-8`, sans renormalisation silencieuse. Les cas analytique constant et diagonal 2×2 sont recoupés sur les six sorties. La relation entre contraste, variance et corrélation est une identité pour une GLCM symétrique normalisée, sous réserve des arrondis numériques ; elle n'est pas assimilée à une corrélation de Pearson parfaite entre colonnes.

L'ordre réel est distance, orientation, puis `asm`, `contrast`, `correlation`, `variance`, `idm`, `entropy`. Le tenseur `(3,4,6)` est aplati en ordre C. `FEATURE_COLUMNS` commence par `asm_d1_a0` et finit par `entropy_d3_a135`. Les quatre métadonnées ne sont pas des entrées du modèle. Le nom d'étape de l'exemple SVM est corrigé en `classifier`, conformément au véritable pipeline ; aucun modèle n'est ajusté pour vérifier cet exemple.

## Dataset et intégrité

Les contrôles lisent les manifestes et rapports existants, sans rouvrir ou rehacher les images Test. Le manifeste officiel sélectionné contient **960 références** sur huit classes ; le manifeste dérivé contient **944 SHA-256 distincts**, avec **315 Train / 315 Validation / 314 Test**. `dotted` possède 35/35/34 observations ; les autres classes, 40/40/40. Le tableau du rapport est comparé à ces métadonnées.

Les rapports historiques documentent **16 groupes de deux fichiers identiques**, tous dans `dotted`, dont **8 groupes inter-partitions officielles**. Le manifeste propre exclut les représentations surnuméraires sans déplacement ni suppression des fichiers originaux ; le nombre de réaffectations des représentants retenus est zéro. Les partitions officielles restent intactes.

La présence de 944 empreintes uniques dans le manifeste implique que ses partitions ne partagent aucun SHA-256. Cette vérification confirme la cohérence des métadonnées et de leurs empreintes archivées, pas une nouvelle vérification binaire des images Test. La garantie concerne les doublons exacts ; elle ne prouve pas l'indépendance de scènes apparentées ni l'absence de quasi-doublons.

Avant correction, 192 empreintes de fichiers protégés et les tailles/dates de modification de 5 674 fichiers bruts ou archives ont été enregistrées localement. Les fichiers suivis hors `rapport/`, les modèles et le CSV local sont protégés par SHA-256. L'inventaire des images utilise uniquement leurs attributs de fichiers, sans lire leur contenu. Les différences sont vérifiées après les opérations. Les originaux du modèle ENSAM et les collections historiques ne sont pas retouchés.

## Résultats et protocoles ML

Le [script de recoupement](verifier.py) vérifie **38 lignes de tableaux** contre les JSON, CSV ou métadonnées sources. La [trace par ligne](metriques_verifiees.csv) conserve les valeurs formatées et leur source. Les indicateurs existants sont seulement lus et arrondis pour comparaison ; ils ne sont pas recalculés à partir des prédictions.

### Phase 06

La comparaison de 18 candidats se fait avec apprentissage sur Train et choix sur Validation. Le SVM historique utilise `StandardScaler → SVC(RBF, C=100, gamma=0.01, random_state=42)` ; le scaler est ajusté sur les seuls 315 Train. La forêt retenue sur Validation comporte 200 arbres, profondeur 12 et feuille minimale de 2. Aucun refit Train+Validation n'est décrit ou exécuté.

La référence demeure le **SVM à huit classes sur Test : accuracy 53,50 %, F1 macro 52,91 %**. Les cinq métriques, les effectifs et les confusions décrits correspondent au [rapport historique](../../docs/results/06_classification/test_final.json). Aucun score Test Random Forest n'existe dans ce protocole. La matrice historique est réutilisée, sans nouvelle prédiction ni nouveau calcul de métrique Test.

### Phase 07

Les quinze plis répétés sur Train sont communs aux stratégies A, B, C et D. C calcule ses groupes dans chaque apprentissage ; D choisit K dans une CV interne, sans consulter le pli externe. Le rapport décrit correctement les composantes connexes, le choix par variance brute, les limites des scores MI et les paramètres SVM hérités du développement de phase 06.

A conserve 72 variables ; B en conserve 60. Les F1 macro Train CV sont respectivement **51,22 ± 5,65 %** et **53,02 ± 3,72 %**. Sur Validation réutilisée, les F1 sont **51,05 %** et **49,92 %**. La suppression est une réduction démontrée de redondance structurelle, pas une amélioration prédictive générale. À gamma fixé, supprimer des coordonnées change la distance du noyau RBF et le poids relatif des informations ; ce mécanisme n'est pas présenté comme une explication causalement mesurée de toutes les erreurs.

Les valeurs C/D, les dispersions, le classement des classes et les scores MI cités sont également recoupés. L'écart-type des plis n'est ni un intervalle de confiance ni un test de significativité. Validation reste un contrôle de développement déjà utilisé, et non un ensemble indépendant.

### Phase 08

Les classes **knitted, cracked, striped, fibrous** sont retenues à partir de Train uniquement, avec la règle préalable F1 moyen moins 0,5 fois sa dispersion. Le sous-ensemble conserve **160 Train et 160 Validation**, les labels, les partitions et les 72 variables. La forêt et le SVM sont comparés sur Train ; seul le SVM retenu est contrôlé sur Validation.

Les valeurs archivées sont **62,50 % d'accuracy**, **62,86 % de F1 macro**, **100/160 prédictions correctes**. Le seuil supérieur à 70 % n'est pas atteint. Le problème comporte moins de classes et la partition évaluée diffère : aucune amélioration équivalente par rapport au Test à huit classes n'est affirmée. La sélection des classes rend la CV conditionnelle à ce choix et Validation reste une donnée de développement réutilisée.

## Interprétation des performances modérées

Les limites sont classées dans le rapport selon le niveau de preuve :

- **Mesuré :** confusions inégales entre classes, performances archivées modérées, duplications structurelles, absence de gain Validation après B, seuil exploratoire non atteint à quatre classes.
- **Établi par les transformations :** perte de couleur, fusion d'intensités lors de la quantification, perte de localisation exacte dans les comptages globaux, absence d'invariance générale à la rotation, redondance algébrique de certains résumés.
- **Plausible, sans effet causal quantifié :** influence de l'éclairage, des échelles apparentes, des motifs visuels proches, des 315 exemples Train et de la compression en six résumés par matrice.
- **À étudier :** autre quantification, autres déplacements ou agrégation d'orientations, avec un protocole Train défini avant calcul. Aucun gain n'est promis.

Aucune ablation ne permet de dire que la conversion en gris ou la quantification explique un pourcentage précis des erreurs. Le rapport conserve cette réserve plutôt que d'inventer une cause unique au score de 53,50 %.

## Application réellement disponible

Les huit routes de [app.py](../../app.py) correspondent au tableau de pages : accueil, dataset, prétraitement, matrices GLCM, caractéristiques, classification, résultats historiques, méthodologie/limites. Les services effectifs sont `image_service.py`, `data_service.py` et `prediction_service.py`, avec visualisations dans `streamlit_app/charts.py`. Aucune couche fictive n'est attribuée au programme.

Le parcours importe une image, convertit en gris, quantifie, calcule les GLCM et les 72 valeurs, puis emploie le pipeline historique vérifié pour une prédiction qualitative. **L'évaluation est une consultation distincte de rapports archivés**, pas une nouvelle mesure sur l'image importée. OpenCV, NumPy, scikit-image, Pandas, scikit-learn, Matplotlib, Pillow et Streamlit sont effectivement intégrés.

L'inférence est conditionnée par la présence, l'empreinte, la version et la structure des artefacts. Le service ne contient pas de fit. Les deux SVM sont distincts ; une inférence Random Forest indisponible n'est pas simulée. Les scores de décision ne sont pas des probabilités calibrées. Les aperçus DTD sont limités à Train. Le blocage des SHA-256 Test connus avant décodage n'est pas une détection universelle de leurs versions réencodées.

## Bibliographie, mise en page et corrections

Les sept entrées existantes sont conservées. La référence scikit-learn est recentrée sur le titre réel de la page SVC et garde la même URL. Les documents primaires Oxford DTD, OpenCV, scikit-image et SVC ont été consultés ; les métadonnées Haralick/Cimpoi et la provenance Streamlit avaient été vérifiées dans la préparation précédente. Aucun auteur, DOI ou résultat bibliographique nouveau n'est inventé.

Corrections effectuées :

1. Jury confirmé, institution abrégée exacte, filière avec `&`, titre officiel anglais et sous-titre français ; date initialement manquante, puis confirmée au jeudi 3 décembre 2026.
2. Synchronisation de l'annexe, du README et de la provenance documentaire avec ces informations.
3. Exemple SVM aligné sur le nom d'étape `classifier` ; équations et algorithmes existants conservés.
4. Conversion en gris décrite comme combinaison pondérée ; distinction entre propriété mathématique et effet empirique préservée.
5. Parcours Streamlit explicité, sans confusion entre prédiction importée et évaluation historique ; perte de géométrie et sensibilité à l'échelle précisées sans nouvelle causalité.
6. Compilation avec vérification de stabilité des fichiers auxiliaires, du sommaire et des listes ; détection des caractères manquants et références non résolues. Les tableaux et figures terminent explicitement le paragraphe précédent afin de ne pas couper une phrase.
7. Ajout du recoupement documentaire reproductible, de sa trace CSV/JSON, de cet audit et de la liste finale de validation.

Les logos, polices, marges et structure du modèle sont préservés. Les 19 figures auditées sont réutilisées avec leurs empreintes, sans retouche ni recalcul de résultat. Les captures d'interface sont des vues d'ensemble réelles, accompagnées d'explications textuelles ; elles ne remplacent pas les tableaux de métriques. Le PDF final est rendu en PNG pour une inspection de toutes les pages et un examen détaillé des pages clés. Les résultats effectifs de cette inspection et des tests sont consignés dans les pièces de livraison, et non supposés à partir du seul succès de compilation.

La livraison contrôlée comporte **47 pages, 19 figures, 14 tableaux, cinq blocs Python et sept références bibliographiques**. La compilation se stabilise après trois passes XeLaTeX et BibTeX, sans référence non résolue, caractère manquant ou débordement `Overfull`. Les 47 pages ont été examinées en planches et les pages clés à taille lisible. La suite autorisée donne **244 réussites, un cas désélectionné, zéro ouverture d'image Test**, en 178,40 secondes. Les deux avertissements concernent l'alias pytest employé par AnyIO et la détection des cœurs physiques par joblib, sans échec de test. Les [preuves d'intégrité](integrite_protegee.json) confirment l'absence de modification des fichiers protégés.

## Informations restantes et décision

La **date de présentation est confirmée au jeudi 3 décembre 2026** ; aucune information de couverture ne reste marquée « À compléter ». L'heure et la durée ne figurent pas dans le modèle adapté et ne sont pas inventées. Aucun autre membre du jury n'est attendu sans nouvelle confirmation. Les contributions individuelles, si elles sont demandées par l'établissement, doivent être précisées par les auteurs ; cet audit ne les attribue pas.

Le rapport est validable scientifiquement dans le périmètre des preuves archivées et des limites explicites. Sa conformité à des consignes institutionnelles non fournies ne peut être certifiée. La remise reste soumise à la relecture finale des étudiants et de Pr. Hammouch. Aucun PowerPoint n'est créé pendant cette tâche.
