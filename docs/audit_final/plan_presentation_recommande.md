# Préparation visuelle de la soutenance — plan indicatif

Ce plan n'est **pas un PowerPoint**. Il organise neuf illustrations pour une cible de 10–15 minutes donnée par la demande. Le nombre de diapositives et les attentes ENSAM restent à confirmer. Les temps proposés sont des repères, pas une obligation institutionnelle.

1. **Titre et question étudiée — environ 45 secondes.** Sujet exact, auteurs et contexte à fournir. Annoncer une classification de textures, pas de sols. Aucune figure décorative nécessaire.
2. **Chaîne de traitement — environ une minute.** [01_chaine_traitement.png](presentation/01_chaine_traitement.png). Expliquer les six étapes et le rôle des GLCM.
3. **Données et fiabilité — environ une minute.** [02_donnees_et_partitions.png](presentation/02_donnees_et_partitions.png). Expliquer 960 chemins initiaux, 944 contenus uniques et 315/315/314 ; les SHA-256 ne prouvent pas l'absence de quasi-doublons.
4. **Prétraitement — environ une minute.** [03_comparaison_pretraitement.png](presentation/03_comparaison_pretraitement.png). Expliquer RGB/BGR, gris et division entière ; l'exemple est synthétique, pas un résultat DTD.
5. **Comprendre la GLCM — environ deux minutes.** [04_comprendre_cooccurrence.png](presentation/04_comprendre_cooccurrence.png). Suivre un couple, compter, symétriser, normaliser. Le zoom est explicitement limité au support 0–3 ; la matrice calculée garde 16 × 16 cases.
6. **Signature de texture — environ une minute.** [05_descripteurs_et_vecteur.png](presentation/05_descripteurs_et_vecteur.png). Donner l'intuition des six mesures et le produit 6 × 3 × 4. Éviter la lecture détaillée des 72 colonnes à l'oral.
7. **Résultat principal — environ une minute trente.** [06_resultats_huit_classes.png](presentation/06_resultats_huit_classes.png). Séparer comparaison Validation et unique Test historique SVM, 53,50 % / 52,91 % F1 macro. La matrice huit classes de la collection rapport peut servir de réserve pour les questions.
8. **Redondance et sélection — environ une minute.** [07_selection_caracteristiques.png](presentation/07_selection_caracteristiques.png). B conserve 60 colonnes et améliore la moyenne CV, mais pas le contrôle Validation. Les barres d'erreur ne sont pas des IC.
9. **Expérience complémentaire — environ une minute.** [08_experience_quatre_classes.png](presentation/08_experience_quatre_classes.png). Montrer les quatre classes et le cas B : 62,50 %, seuil >70 % non atteint. Ne pas annoncer un progrès équivalent sur huit classes.
10. **Démonstration et limites — environ une minute trente.** [09_application_streamlit.png](presentation/09_application_streamlit.png), vraie capture déjà existante. Prévoir éventuellement une démonstration courte sur un import autorisé ou l'exemple synthétique. Confirmer les artefacts locaux et désactiver la traduction du navigateur. Aucune nouvelle mesure de performance pendant la soutenance.
11. **Conclusion et questions — environ 45 secondes.** Répondre au sujet, rappeler ce qui fonctionne et ce qui n'est pas démontré. Pas de promesse d'un score supérieur par changement de paramètres.

## Figures de réserve

Pour répondre aux questions, conserver accessibles la confusion huit classes, la confusion Validation quatre classes, la table des 72 entrées et les six formules de la collection rapport. Ne pas surcharger les diapositives principales avec ces tableaux.

## Préparation à valider par les étudiants

Rôles des intervenants, durée autorisée exacte, matériel, résolution du projecteur, connexion réseau, disponibilité des modèles et consignes du professeur. Prévoir une solution hors réseau fondée sur les rapports et captures authentiques si l'inférence ne peut pas être lancée. Aucun écran simulé ne doit remplacer une fonctionnalité indisponible.
