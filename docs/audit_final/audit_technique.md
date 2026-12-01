# Audit technique — architecture, données et reproductibilité

## État de référence et inventaire

Base : `main` = `origin/main` = `d8b3124a844157d5ca5edb357654d31a2a8737f5`, working tree propre au départ. L'audit travaille sur `feat/final-scientific-audit`. La PR #5 a intégré les quatre commits `c9839a0`, `4076b35`, `bb73dde`, `6bf5baf`, par merge à deux parents. Le commit local `6e4b03b` de traduction est préservé sur `feat/phase09-streamlit-dashboard`, non publié et absent de la base. Aucun rebase, squash, suppression de branche ou modification du code métier n'est effectué.

L'inventaire AST des Python suivis et les empreintes des documents, JSON, CSV de métadonnées et dépendances sont conservés dans [preuves_audit.json](preuves_audit.json). Les numéros de ligne des fonctions sont des localisateurs du code audité, pas une certification d'absence de défaut.

## Organisation réelle

- `glcm_texture/` : prétraitement, GLCM, descripteurs, classification, sélection, expérience quatre classes et rendu scientifique.
- `scripts/` : étapes exclusives de préparation, extraction et expérimentation ; rendus de figures séparés des entraînements.
- `tests/` : formules analytiques, entrées invalides, métadonnées, rôles des partitions, CV, reproductibilité et vues Streamlit.
- `data/metadata/` : manifestes officiels et dérivés versionnés. `data/raw/`, `data/downloads/`, `data/processed/`, `data/models/` et `data/generated/` restent locaux et ignorés.
- `docs/results/` : résultats expérimentaux figés ; `docs/screenshots/` : figures et captures authentiques avec manifestes.
- `app.py`, `.streamlit/`, `streamlit_app/` : interface séparée du package scientifique. Voir l'[audit Streamlit](audit_streamlit.md).

Le sens de dépendance inclut quelques imports depuis `glcm_texture` vers `scripts` pour les classes et schémas. Pour ce mini-projet, cela fonctionne depuis la racine, mais le package n'est pas une bibliothèque distribuée indépendante de ses scripts. Un futur emballage Python pourrait isoler ces constantes ; ce n'est pas nécessaire à l'audit et aucune refonte n'est engagée.

## Données et scripts de préparation

`prepare_dtd.py` vérifie les chemins d'archive, la présence des fichiers extraits, les annotations et les doublons ; l'audit officiel demeure bloqué pour l'entraînement tant que les contenus inter-partitions ne sont pas traités. **Ne pas relancer ce script pour l'audit**, car il décode les images Test.

`create_leakage_free_splits.py` groupe par SHA-256, vérifie l'unicité et les classes, alloue un représentant par groupe de manière déterministe et refuse les sorties existantes. Ses modes d'audit complets relisent les images : ils ne sont pas exécutés en phase 10A. Les preuves actuelles viennent des manifestes, des rapports et des empreintes des 30 annotations. La présence et les dimensions déclarées des 944 références sont vérifiées sans décodage.

L'archive et les images restent locales. La taille logique historique extraite est de 633 496 239 octets répartis dans 5 673 fichiers. La somme d'archive est calculée localement, pas publiée indépendamment par Oxford. Le contrôle final conserve tailles et dates de modification des fichiers bruts, sans prétendre à un nouveau contrôle visuel de leur contenu.

## Prétraitement, types et stabilité

Le chargement par octets prend en charge les chemins Unicode Windows. L'ordre BGR/RGB est explicite. Les données scientifiques de prétraitement sont `uint8`, à deux dimensions après conversion ; les flottants ou canaux ambigus sont refusés sans remise à l'échelle. Les fichiers alpha sont décodés sans alpha. La rotation EXIF est ignorée selon la convention historique.

Les GLCM de comptage sont `uint32`, les probabilités `float64`. La taille minimale 4 × 4 garantit des paires pour toutes les configurations. Les six fonctions acceptent uniquement des matrices carrées, finies, positives ou nulles, normalisées à `1e-8` près. L'entropie ignore les zéros et la corrélation constante suit une convention explicite à zéro. Les contrôles ne modifient pas l'entrée.

`extract_features.py` lit le manifeste dans l'ordre figé et ne reçoit ni label ni partition dans `_features_from_bgr`. Il exporte les valeurs à 17 chiffres significatifs, après vérification des empreintes et dimensions des sources ; sortie CSV exclusivement sous `data/processed/`, création exclusive. Il ne doit pas être relancé ici : les caractéristiques des 944 images existent déjà et incluent le Test historique.

## Pipelines et artefacts

Les trois pickles sélectionnés sont présents et leurs SHA-256 correspondent aux rapports :

- Phase 06 : `scaler → classifier`, 72 entrées, scaler ajusté sur 315 Train ; SVC RBF `C=100`, `gamma=0.01`.
- Phase 07 B : `selection → scaler → classifier`, 72 entrées au Pipeline, sélection structurelle vers **60 entrées du scaler et du SVM**, ajustement sur 315 Train. Ne pas confondre dimension d'entrée du Pipeline et dimension après sélection.
- Phase 08 : `scaler → classifier`, 72 entrées, scaler ajusté sur 160 Train, quatre classes d'origine.

L'inspection des attributs des pickles authentifiés ne lance ni `fit` ni `predict`. Les noms de classes d'un estimateur peuvent être triés différemment des lignes d'un rapport : l'inférence associe les scores à `model.classes_`, les confusions utilisent l'ordre `classes` de leur JSON. La forêt aléatoire n'a pas d'artefact d'inférence sauvegardé ; aucun faux substitut n'est créé.

Les fichiers de tentative unique Test / Validation et les modèles ne sont jamais effacés ni réécrits. La sécurité d'un pickle suppose la confiance dans le dépôt et ses empreintes ; ce n'est pas un format sûr pour importer un fichier arbitraire fourni par un utilisateur.

## Dépendances et portabilité

Python 3.12 et dépendances scientifiques existantes ; versions effectivement importables consignées dans les preuves. `requirements.txt` couvre le calcul, `requirements-app.txt` ajoute Streamlit/Pandas, `requirements-dev.txt` les tests. Aucun paquet, outil de capture ou skill ENSAM n'est installé pendant cette phase.

Les chemins applicatifs sont relatifs à la racine calculée depuis `__file__`. Un clone sans DTD et sans modèles conserve le laboratoire synthétique, les rapports et l'interface ; aperçus et inférence signalent leur indisponibilité. Les dépendances transitives ne sont pas intégralement verrouillées et les pickles exigent la version historique compatible de scikit-learn. Une réinstallation n'est donc pas une garantie de reproductibilité binaire sur toute plateforme.

## Tests autorisés et protection

Commande ajoutée, sans modification des tests historiques :

```powershell
$env:MPLBACKEND = "Agg"
$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
& .\.venv\Scripts\python.exe -m scripts.test_audit_safely
```

Résultat local : **244 réussites, 1 cas désélectionné**, en 148,71 secondes ; zéro tentative d'ouverture d'image Test sur 320 chemins officiels/dérivés protégés. Le cas exclu est `tests/test_feature_extraction.py::test_two_real_images_per_partition_are_finite_reproducible_and_unchanged[test]`. L'avertissement AnyIO `PytestRemovedIn10Warning` concerne un alias de pytest, pas un résultat scientifique erroné.

Certains tests historiques ajustent des estimateurs et calculent des métriques **sur leurs fixtures synthétiques**, pour vérifier les gardes et formules. Les tests Streamlit effectuent aussi une inférence qualitative sur une texture synthétique sans label. Cela ne relance ni expérience DTD, ni prédiction historique Validation/Test, ni entraînement d'un modèle sauvegardé.

Le lanceur ajoute un garde Python `open` sur les chemins réels Test ; il ne constitue pas une isolation de sécurité complète contre du code natif malveillant. Les scripts d'audit n'ouvrent aucune image DTD pour les figures nouvelles. Une photographie de l'état initial protège par SHA-256 tous les fichiers suivis existants et les artefacts locaux ; les modifications brutes sont contrôlées par taille/date. Les caches et nouveaux fichiers d'audit sont les seules écritures attendues.

## Reproduction des illustrations

```powershell
& .\.venv\Scripts\python.exe -m scripts.audit_final --stage preuves --output data/generated/10a_audit/reproduction
& .\.venv\Scripts\python.exe -m scripts.audit_final --stage rapport --output data/generated/10a_audit/reproduction
& .\.venv\Scripts\python.exe -m scripts.audit_final --stage presentation --output data/generated/10a_audit/reproduction
& .\.venv\Scripts\python.exe -m scripts.audit_final --stage manifeste --output data/generated/10a_audit/reproduction
```

Choisir une sortie neuve. Les sorties existantes ne sont pas écrasées. Les vérifications de métadonnées et calculs synthétiques sont réexécutés, **pas les expériences ML**. Les sources historiques copiées restent identiques octet par octet. Les rendus Matplotlib peuvent différer au niveau des pixels après changement de version ou de police ; les versions et empreintes permettent d'identifier cet écart.

## Limites techniques à conserver dans le bilan

Le correctif de traduction du navigateur n'est pas intégré à `main`. L'authentification et le déploiement multi-utilisateur Internet ne font pas partie du périmètre validé. Les contrôles d'intégrité sont adaptés à un dépôt de confiance et ne remplacent pas un audit de sécurité complet. L'existence de tests et de figures ne certifie ni l'absence de tout défaut ni une conformité au modèle ENSAM encore non fourni.
