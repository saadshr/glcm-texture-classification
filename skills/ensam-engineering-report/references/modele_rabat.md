# Profil du modèle ENSAM Rabat fourni

Modèle inspecté : `template_ENSAM_complet`, fourni explicitement par l'utilisateur. Il contient une classe `rapport.cls`, une couverture, des logos ENSAM/Université Mohammed V et un exemple PDF. Le README le présente comme un modèle PFE ; le projet GLCM est un mini-projet universitaire. Ne pas reprendre automatiquement les mentions de diplôme, entreprise ou encadrement professionnel.

## Caractéristiques observées

- Base `report`, A4, 12 points, XeLaTeX et Times New Roman.
- Marges de la classe : 2,5 cm à gauche/droite, 2 cm en haut, 3,5 cm en bas.
- Couverture : logos institutionnels latéraux, établissement et formation centrés, titre encadré par deux règles, auteurs et encadrement, année universitaire.
- En-têtes/pieds avec chapitre, section et pagination ; numérotation des figures et tableaux par chapitre.
- Quatre chapitres principaux, introduction et conclusion générales, bibliographie `ieeetr`, annexes.
- Le README annonce un interligne 1,5, mais la classe inspectée ne l'active pas : l'adaptation doit l'implémenter explicitement si ce choix est retenu.

Le modèle initial contient de l'anglais, des années figées et du texte de remplissage. Remplacer ces éléments selon les données validées. Ses résumés multilingues et pages personnelles sont des éléments du modèle PFE, pas la preuve d'une exigence confirmée pour tout mini-projet. Le chemin du guide cité par son README n'est pas présent dans le dossier inspecté : ne pas affirmer l'avoir lu.

## Décisions à prendre pour chaque rapport

Confirmer le type de travail, les langues, les auteurs, la filière, l'année et les champs de couverture. Un rapport commun ne justifie pas d'inventer une entreprise ou un diplôme. Copier les logos sans retouche depuis le modèle fourni. Les informations nécessaires non confirmées restent « À compléter ».

Adapter les chapitres au sujet effectif. Les résumés français et anglais, les exemples de code et la bibliographie suivent la demande du projet et ses consignes confirmées. Si une coloration externe n'est pas nécessaire, une solution locale sans shell-escape évite une dépendance supplémentaire. Les métadonnées propres au projet doivent être conservées séparément de ce profil générique.
