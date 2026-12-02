# 01_diapositive

Nous sommes Saad Sahraoui et Hassna Aitiaz, en filière INDIA à l’ENSAM Rabat. Sous l’encadrement du professeur Hammouch, nous avons réalisé un pipeline de classification de textures par matrices de cooccurrence. L’objectif de cette soutenance est surtout d’expliquer comment les relations entre pixels deviennent des caractéristiques numériques.

---

# 02_diapositive

Une texture désigne ici une organisation locale d’intensités ou de motifs, par exemple des bandes, un damier, un tricot ou des fissures. Ces photographies sont des aperçus de Train issus du DTD, et non des résultats de prédiction. La difficulté est de représenter numériquement ces motifs malgré les variations de vue, d’éclairage et d’échelle. Nous cherchons une description statistique interprétable qui permette ensuite la classification.

---

# 03_diapositive

Notre démarche comporte quatre objectifs : comprendre et implémenter la GLCM, extraire ses six descripteurs, comparer les classifieurs et développer une interface pédagogique. Le pipeline transforme une image en niveaux de gris, quantifie les intensités, construit douze GLCM puis un vecteur de soixante-douze valeurs. Les résultats sont conservés dans des rapports reproductibles et présentés par l’application.

---

# 04_diapositive

Nous utilisons un sous-ensemble du Describable Textures Dataset de l’équipe Oxford VGG. Huit catégories sont sélectionnées. L’audit initial portait sur neuf cent soixante chemins, mais les empreintes SHA-256 révélaient seize paires de contenus identiques dans dotted, dont huit traversaient plusieurs partitions officielles. Un manifeste expérimental dérivé conserve neuf cent quarante-quatre contenus uniques : trois cent quinze Train, trois cent quinze Validation et trois cent quatorze Test. Les annotations officielles restent intactes. Le manifeste propre ne partage aucune empreinte entre partitions ; ce contrôle ne prouve pas l’absence de quasi-doublons visuels.

---

# 05_diapositive

Le chargement OpenCV fournit une image BGR uint8. L’ordre des canaux est explicite : le passage en RGB sert à l’affichage, tandis que le gris est calculé avec le code de conversion adapté. Les trois vues montrent le même exemple Train, sans changement de l’image officielle. La quantification réduit les intensités à des indices de zéro à quinze. Pour afficher ces indices, nous utilisons une échelle de gris ; cet affichage ne modifie pas les valeurs utilisées dans la GLCM.

---

# 06_diapositive

Une image couleur possède trois canaux. OpenCV combine rouge, vert et bleu suivant la relation pondérée affichée, avec les arrondis propres à sa conversion uint8. Le vert contribue davantage à la luminance. Notre fonction to_grayscale appelle cvtColor en respectant l’ordre BGR ou RGB. Le code montré est fidèle à ce chemin. Cette réduction facilite une description de texture fondée sur les intensités, mais supprime l’information chromatique ; nous n’avons pas mesuré par ablation son effet sur l’accuracy.

---

# 07_diapositive

La quantification est déterministe et indépendante de l’étendue des valeurs de chaque image : le niveau de gris entier est divisé par seize. Les valeurs de zéro à quinze deviennent le niveau zéro ; de seize à trente et un, le niveau un ; deux cent cinquante-cinq devient quinze. Le nombre de cases d’une GLCM passe de deux cent cinquante-six au carré à seize au carré, soit deux cent cinquante-six cases. C’est un compromis de représentation, pas la preuve que seize niveaux est optimal. Les aperçus sont affichés avec une échelle fixe.

---

# 08_diapositive

La GLCM répond à la question suivante : à une distance et une direction données, combien de fois un pixel de niveau i possède-t-il un voisin de niveau j ? L’exemple synthétique quatre par quatre vient de l’audit du projet. Il n’est pas une image DTD. Pour une distance de un et un angle nul, on regarde le pixel immédiatement à droite. Le couple zéro, un est par exemple observé entre les deuxième et troisième pixels de la première ligne. Dans notre pipeline, les seize niveaux possibles donnent toujours une matrice seize par seize, même si cet exemple n’utilise que quatre niveaux.

---

# 09_diapositive

On parcourt chaque pixel qui possède un voisin valide, sans bouclage aux bords. L’indice de ligne de C est le niveau du pixel de référence ; l’indice de colonne est celui du voisin. Le code montre seulement le comptage orienté horizontal à distance un. Sur une grille quatre par quatre, il existe quatre lignes de trois paires, soit douze couples. Le couple zéro vers un apparaît deux fois, donc C zéro un vaut deux. La matrice affichée ne montre que son bloc actif zéro à trois ; les autres cases de la matrice seize par seize sont nulles.

---

# 10_diapositive

Les coordonnées d’image augmentent vers le bas pour les lignes. Dans scikit-image, à distance un, zéro degré signifie droite, quarante-cinq degrés bas-droite, quatre-vingt-dix degrés bas, et cent trente-cinq degrés bas-gauche. Les décalages entiers résultent de l’arrondi de d sinus theta et d cosinus theta. Cela crée une redondance structurelle : aux angles diagonaux, les distances un et deux donnent le même déplacement. La phase sept l’a vérifiée exactement sur Train et Validation, sans consulter les caractéristiques Test. Les distances trois diagonales donnent deux, plus ou moins deux. Les paramètres sont fixés dans le projet ; leur optimalité n’a pas été établie par une ablation.

---

# 11_diapositive

La matrice orientée C conserve l’ordre des deux niveaux. Le paramètre symmetric vrai ajoute sa transposée : S égale C plus C transposée. Cela double aussi les comptes diagonaux, ce qui est normal. Ici la somme de C vaut douze et celle de S vingt-quatre. La normalisation divise chaque case de S par vingt-quatre ; P est symétrique et sa somme vaut un. Par exemple, la case deux deux passe de deux à quatre puis à quatre sur vingt-quatre. Cette transformation est exactement celle utilisée par graycomatrix avec symmetric et normed vrais.

---

# 12_diapositive

Pour chaque P, nous calculons six descripteurs. L’ASM est la somme des probabilités au carré, et non sa racine appelée énergie. Le contraste pondère les écarts de niveaux au carré. La corrélation mesure la dépendance centrée entre les deux marges ; nous retournons zéro si une marge est constante. La variance est celle de la marge des lignes, centrée sur mu x. L’IDM favorise les couples de niveaux proches. L’entropie en base deux décrit la dispersion ; les probabilités nulles ne contribuent pas. Ces six formules sont implémentées en NumPy et vérifiées par les tests du projet.

---

# 13_diapositive

Les trois distances et les quatre directions donnent douze matrices normalisées. Chacune produit six valeurs, soit soixante-douze caractéristiques. Le tenseur intermédiaire a la forme trois, quatre, six. L’aplatissement en ordre C parcourt d’abord la distance, puis l’angle, puis les descripteurs ASM, contraste, corrélation, variance, IDM et entropie. Les noms de colonnes rendent cet ordre traçable. Aucun label, chemin ou nom de partition n’est une caractéristique. Le pipeline initial est conservé malgré les douze colonnes diagonalement redondantes identifiées en phase sept.

---

# 14_diapositive

Le SVM RBF et la forêt aléatoire sont appris exclusivement sur Train. Le StandardScaler est inclus dans le pipeline du SVM et n’est ajusté que sur les observations d’apprentissage ; la forêt n’exige pas de normalisation. En phase six, les hyperparamètres sont comparés sur Validation et le SVM C cent, gamma zéro virgule zéro un est retenu. Test n’a été évalué qu’après cette sélection et n’est jamais réutilisé ici. Les métriques sont accuracy, précision macro, rappel macro et F1 macro, ainsi que balanced accuracy. La phase sept utilise une validation croisée répétée dans Train ; la phase huit compare ses modèles par validation croisée sur Train filtré.

---

# 15_diapositive

Le résultat principal est celui du SVM sur le Test historique à huit classes : cinquante-trois virgule cinquante pour cent d’accuracy et cinquante-deux virgule quatre-vingt-onze pour cent de F1 macro. Le rapport indique cent soixante-huit prédictions correctes parmi trois cent quatorze. La matrice est une visualisation du JSON historique, sans nouvelle prédiction ni recalcul de métrique. Les lignes représentent les vraies classes et les colonnes les prédictions. Knitted est reconnu dans trente-deux cas sur quarante ; woven seulement dans treize cas sur quarante. Banded vers chequered compte douze confusions, cracked vers fibrous dix. Ce sont des constats observés, sans attribution causale.

---

# 16_diapositive

L’expérience complémentaire sélectionne knitted, cracked, striped et fibrous selon le F1 moyen et la stabilité des prédictions hors pli sur les seules observations Train. Elle conserve soixante-douze caractéristiques et quarante Train et quarante Validation par classe. Le SVM est choisi sur Train : accuracy moyenne soixante-six virgule quatre-vingt-huit pour cent, contre cinquante-neuf virgule trente-huit pour la forêt. Une seule vérification historique sur Validation donne soixante-deux virgule cinquante pour cent d’accuracy et soixante-deux virgule quatre-vingt-six pour cent de F1 macro, soit cent images correctes sur cent soixante. Le seuil exploratoire de soixante-dix pour cent n’est pas atteint. Validation a déjà servi au développement ; elle n’est pas un test indépendant. Cette tâche restreinte n’est pas directement comparable au résultat Test à huit classes.

---

# 17_diapositive

GLCM Texture Analyzer est une application Streamlit à huit pages : tableau de bord, dataset, prétraitement, matrices GLCM, caractéristiques, classification, résultats et limites. La capture affichée est une capture réelle déjà conservée dans le projet. L’utilisateur importe une image, observe le gris et la quantification, explore les matrices et les descripteurs, puis peut utiliser le SVM historique si ses artefacts et leurs empreintes sont disponibles. Aucun entraînement automatique n’est lancé. Les scores de décision ne sont pas des probabilités calibrées. Les pages de résultats lisent les rapports historiques. La prédiction interactive reste une démonstration qualitative.

---

# 18_diapositive

Nous avons implémenté une chaîne complète, interprétable et reproductible, mais ses performances restent modérées. La perte de couleur et la quantification sont des propriétés mathématiques ; leur contribution aux erreurs n’a pas été isolée expérimentalement. Le faible nombre de Train, la variabilité et le recouvrement visuel des classes, la sensibilité aux directions et à l’échelle et l’agrégation globale sont des limites plausibles. La redondance diagonale est, elle, vérifiée. La phase sept a réduit soixante-douze à soixante colonnes et amélioré la moyenne CV, sans améliorer le contrôle Validation : réduire la dimension ne garantit pas un progrès. Les perspectives, non réalisées, sont davantage de données, des descripteurs couleur, des descriptions locales et éventuellement du deep learning dans un autre périmètre. Merci ; nous sommes prêts à répondre aux questions.