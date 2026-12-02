# Contrôle qualité du diaporama final

La présentation suit les **18 pages imposées**, en français, pour une soutenance
de 10–15 minutes. La rédaction du rapport, les scripts scientifiques, les
manifestes, les images originales et les résultats historiques sont inchangés.

## Revue scientifique

- Les données documentées sont 960 références initiales, 944 contenus uniques,
  huit catégories et les partitions 315/315/314. Les exemples visuels proviennent
  exclusivement de Train ; les métadonnées permettent de vérifier leur provenance.
- La conversion utilise OpenCV avec ordre BGR explicite ; le RGB est une vue
  d'affichage. La quantification est `gray // 16`, sans normalisation par image.
- Le cas synthétique 4×4 reprend l'exemple déjà audité. Le bloc actif 0–3 est
  clairement distingué de la matrice complète 16×16. Les 12 couples orientés,
  `C + Cᵀ`, les 24 comptes symétriques et la normalisation sont expliqués.
- Les directions suivent les coordonnées image : les lignes augmentent vers
  le bas. Les déplacements diagonaux de d=1 et d=2 coïncident après arrondi.
- Les six formules correspondent au code : ASM sans racine, contraste,
  corrélation avec convention zéro pour marge constante, variance de la marge
  des lignes, IDM avec écart au carré et entropie en base 2 sur P strictement positif.
- Le vecteur conserve les 72 colonnes, dans l'ordre distance → angle → descripteur.
- Le SVM Test huit classes conserve **53,50 % / 52,91 % / 168 sur 314**.
  L'expérience quatre classes conserve **62,50 % / 62,86 % / 100 sur 160 Validation**.
  Aucune nouvelle métrique n'est calculée à partir de prédictions.
- La restriction à quatre classes et la réutilisation de Validation sont visibles.
  Le seuil de 70 % est explicitement non atteint. Les perspectives sont marquées
  comme non expérimentées. Aucune causalité quantitative n'est attribuée à la
  couleur perdue ou à la quantification sans ablation.

## Revue visuelle et corrections

Les 18 diapositives ont été rendues par **Microsoft PowerPoint**, en lecture seule,
en PNG 2560×1440. Les planches-contact ont été examinées, puis les pages ont été
contrôlées à une taille permettant de lire leur contenu, par paires ou individuellement.
Les pages de formules et de résultats ont reçu une revue rapprochée.

- Pages 1–4 : identité ENSAM, noms, date, contexte, pipeline et distribution.
- Pages 5–7 : même exemple Train, ordre des canaux, code, échelles et quantification.
- Pages 8–10 : positions des voisins, comptage orienté, code et conventions spatiales.
- Page 11 : séparation claire des trois matrices, formules et indices.
- Page 12 : taille et espacement des six formules, interprétations et conventions.
- Pages 13–14 : 72 valeurs, ordre des colonnes, partitions et rôle du scaler.
- Pages 15–16 : classes lisibles, comptes exacts, métriques et avertissements visibles.
- Page 17 : capture Streamlit authentique et liste lisible des huit pages.
- Page 18 : conclusion et séparation entre constats, limites plausibles et perspectives.

Les corrections de production ont porté sur l'espace vertical des équations,
les libellés des matrices de confusion, la suppression d'une capture secondaire
trop petite et la sélection d'un exemple de tricot sans motif de marque.
L'indentation Python est conservée grâce à `xml:space="preserve"` ; le code de
comptage est aussi extrait du PPTX et analysé syntaxiquement, afin de contrôler
le fichier livré et pas seulement son générateur.

Le PDF est un véritable export PowerPoint de 18 pages. Il a été rendu par Poppler ;
la couverture, les formules et les résultats ont été vérifiés. Les pages de code
modifiées lors de la dernière correction font l'objet d'une nouvelle vérification.

## Contrôles automatisés

Le résultat détaillé, les empreintes de livraison et le nombre de contrôles
réussis sont dans [validation/livraison.json](validation/livraison.json).
La validation OOXML fournie par le skill `pptx` est exécutée sur le fichier final.

Les contrôles couvrent les données et colonnes, les ressources et leurs empreintes,
l'absence de `fit`/`predict` dans les scripts de production, les 18 slides et notes,
la syntaxe XML, les valeurs scientifiques affichées, le graphique natif et son
classeur, neuf équations Office Math, le texte éditable, le code Python extrait,
les 18 PNG non vides, les 18 pages PDF et l'absence de changement suivi hors de
ce dossier. Ils n'ouvrent aucune image Test et n'exécutent aucune évaluation ML.

## Avertissements conservés et limites

- PPT Master valide le deck sans erreur bloquante. Ses avertissements consultatifs
  concernent le groupement des objets locaux et l'écriture équivalente de coordonnées
  de rotation ; ils ne signalent pas d'erreur scientifique ni de contenu manquant.
  Les objets restent éditables, mais certains éléments doivent être sélectionnés
  ensemble manuellement pour une modification groupée.
- PowerPoint signale 12 hauteurs de texte à inspecter pour les libellés inclinés
  des deux matrices de confusion. Cette mesure ne tient pas correctement compte
  de leur rotation ; les rendus ont été inspectés et les libellés restent complets,
  séparés et dans la diapositive. Aucun avertissement de formule ne subsiste.
- Le graphique natif peut normaliser légèrement la mise en page du SVG ; c'est
  son rendu PowerPoint effectif, avec les effectifs affichés, qui a été vérifié.
- La capture Streamlit illustre l'interface ; son texte détaillé n'est pas destiné
  à être lu intégralement pendant l'oral. Les huit pages sont listées en texte natif.
- La durée orale reste à confirmer par les deux étudiants. Les notes comportent
  environ 1 660 mots ; les démonstrations et pauses doivent rester dans le temps prévu.
- Le rendu est vérifié avec PowerPoint et le PDF, pas avec tous les logiciels de
  présentation. Aucun nouvel outil ou paquet n'a été installé.

La suite scientifique historique n'est pas relancée pour cette livraison de
documentation : aucun algorithme ou modèle n'a été modifié, et le test historique
qui ouvre des images Test doit rester exclu.
