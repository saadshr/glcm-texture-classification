# Liste de validation finale du rapport

Contrôle du 1er décembre 2026. Les sources détaillées figurent dans le [bilan d'audit](rapport_audit_final.md), la [trace numérique](metriques_verifiees.csv) et les [preuves d'intégrité](integrite_protegee.json).

## Administration et modèle

- [x] Saad Sahraoui et Hassna Aitiaz figurent dans l'ordre confirmé.
- [x] Pr. Hammouch est à la fois encadrant et seul membre du jury confirmé.
- [x] ENSAM Rabat, filière INDIA avec le libellé exact « IA & Santé Digitale », année 2026–2027.
- [x] Titre officiel « GLCM-Based Texture Classification » et sous-titre français.
- [x] Logos, Times New Roman, marges A4 et identité du modèle fourni conservés.
- [x] Aucun prénom d'encadrant, horaire, durée, autre membre du jury ou exigence institutionnelle inventé.
- [ ] Date de présentation à fournir par les étudiants ; champ « À compléter » conservé.

## Données et méthode

- [x] Huit classes ; 960 références officielles ; 944 SHA-256 distincts dans le manifeste dérivé.
- [x] Train 315, Validation 315, Test 314 ; répartition par classe vérifiée.
- [x] 16 groupes dupliqués et 8 groupes inter-partitions documentés ; aucune réaffectation des représentants retenus.
- [x] Garantie limitée aux doublons exacts, sans prétendre exclure tous les quasi-doublons.
- [x] OpenCV, ordre BGR/RGB, conversion en gris et quantification `gray // 16` conformes au code.
- [x] GLCM `(16,16,3,4)`, distances 1/2/3, angles 0/45/90/135°, paires hors image exclues.
- [x] Comptage orienté, symétrie avec diagonale doublée et normalisation par configuration distingués.
- [x] Douze colonnes redondantes dues aux décalages diagonaux expliquées ; signature originale préservée.
- [x] Six formules, variance marginale, entropie en bits et corrélation constante à zéro vérifiées.
- [x] Exemples synthétiques et noms des 72 colonnes validés ; quatre métadonnées exclues des entrées.

## Expériences et interprétation

- [x] 38 lignes de tableaux recoupées avec les archives ; concordance des JSON/CSV contrôlée.
- [x] Référence huit classes : Test SVM 53,50 % d'accuracy, 52,91 % de F1 macro.
- [x] Phase 07 : 72/60 variables, gain CV sans gain Validation ; C/D et leurs limites documentés.
- [x] Quatre classes : knitted, cracked, striped, fibrous ; 160 Train / 160 Validation.
- [x] Validation quatre classes : 62,50 %, F1 macro 62,86 %, 100/160 correctes ; seuil de 70 % non atteint.
- [x] Expérience complémentaire et contrôle de développement réutilisé, sans comparaison équivalente avec le Test à huit classes.
- [x] Constats mesurés, pertes mathématiques et explications plausibles séparés ; aucune causalité chiffrée non mesurée.
- [x] Aucun nouvel entraînement historique, nouvelle expérience ML ou recalcul des prédictions/métriques historiques.

## Application et livraison

- [x] Huit pages décrites selon les routes et services réels.
- [x] Parcours importation → gris → quantification → GLCM → descripteurs → classification explicité.
- [x] Évaluation historique distincte de la prédiction qualitative ; aucune inférence Random Forest fictive.
- [x] Artefacts vérifiés, états indisponibles et limites des scores non calibrés explicités.
- [x] OpenCV, NumPy, scikit-image, Pandas, scikit-learn, Matplotlib, Pillow et Streamlit effectivement utilisés.
- [x] Suite autorisée : **244 tests réussis, 1 désélectionné**, deux avertissements d'outillage ; **0 ouverture Test sur 320 chemins protégés**.
- [x] 192 empreintes protégées et 5 674 tailles/dates de fichiers bruts ou archives inchangées ; modèles conformes aux archives.
- [x] PDF compilé et pagination stabilisée ; **47 pages, 19 figures, 14 tableaux, 5 exemples Python et 7 références**.
- [x] Toutes les pages rendues et inspectées en planches ; couverture, sommaire, équations, matrices, tableaux, bibliographie et annexes examinés en détail.
- [x] Aucun débordement, référence manquante, caractère absent, bloc de code coupé ou page vide constaté ; les flottants ne coupent plus les phrases.
- [x] Sources, PDF, méthode de compilation, bilan, corrections, trace numérique et informations manquantes disponibles.

La seule donnée administrative restant à compléter sur la couverture est la **date de présentation**. Une dernière relecture par les auteurs et l'encadrant reste nécessaire avant la remise institutionnelle. Cette liste valide les contrôles effectués et ne certifie pas des règles ENSAM non fournies. Aucun PowerPoint n'a été créé.
