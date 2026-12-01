# Phase 06 — résultats et commentaires

## Périmètre mesuré

Les 72 caractéristiques GLCM existantes ont été comparées avec un SVM RBF et une forêt aléatoire. L'audit confirme 944 lignes, quatre métadonnées, huit classes, aucune valeur manquante ou infinie, aucun chemin ou SHA-256 répété, aucun vecteur numérique exactement dupliqué et zéro SHA-256 partagé entre partitions. Les colonnes sont exactement `FEATURE_COLUMNS`. Les distributions et les manifestes sont inchangés.

Le [protocole](phase06_protocol.md) a été figé et testé avant la recherche : 315 images pour l'ajustement, 315 pour la sélection et 314 pour l'évaluation finale. Dix-huit configurations prédéfinies ont été comparées exclusivement sur Validation. Le StandardScaler du SVM n'a vu que les 315 observations Train. Aucun réajustement sur Train + Validation n'a été effectué.

## Comparaison sur Validation

Les valeurs ci-dessous sont des pourcentages, affichés à deux décimales. Les rapports [validation.json](results/06_classification/validation.json) et [test_final.json](results/06_classification/test_final.json) conservent les mesures complètes, les matrices de confusion et les rapports par classe.

- **SVM RBF retenu dans sa famille :** `C=100`, `gamma=0.01`, `random_state=42`. Accuracy **51,43 %**, Precision macro **52,86 %**, Recall macro **51,12 %**, Macro F1 **51,05 %**, Balanced Accuracy **51,12 %**.
- **Forêt aléatoire retenue dans sa famille :** 200 arbres, `max_depth=12`, `min_samples_leaf=2`, `max_features="sqrt"`, `random_state=42`, `n_jobs=1`. Accuracy **47,94 %**, Precision macro **49,94 %**, Recall macro **47,59 %**, Macro F1 **47,76 %**, Balanced Accuracy **47,59 %**.

Le SVM `svm_11` est sélectionné parce qu'il maximise le critère primaire prédéfini, Macro F1 sur Validation. Cette différence observée sur un seul découpage ne constitue pas une démonstration de supériorité statistique générale.

![Comparaison exclusivement sur Validation](screenshots/06_classification/comparaison_modeles_validation.png)

## Évaluation finale unique sur Test

Le seul modèle évalué sur Test est le SVM déjà ajusté et sélectionné. Un marqueur local a réservé l'unique tentative avant la prédiction ; le rapport consigne un seul appel d'évaluation. Les cinq métriques et le rapport par classe ont été calculés à partir de ce même vecteur de prédictions, sans entraînement supplémentaire.

Résultats sur **314 images**, dont **168 correctement classées** : Accuracy **53,50 %**, Precision macro **53,93 %**, Recall macro **53,44 %**, Macro F1 **52,91 %**, Balanced Accuracy **53,44 %**. Aucun score Test de la forêt n'est calculé : le comparer après sélection aurait utilisé le jeu réservé pour une seconde comparaison de modèles.

![Confusion de l'évaluation finale](screenshots/06_classification/matrice_confusion_test_final.png)

La classe `knitted` atteint un rappel de **80 %** (32/40), tandis que `woven` atteint **32,5 %** (13/40). Les performances varient donc selon les attributs perceptifs, même avec des effectifs presque équilibrés. La matrice de confusion permet d'examiner les erreurs précises ; ces observations ne servent pas à relancer la recherche ou à modifier les caractéristiques dans cette phase.

## Figures et reproductibilité

L'[inventaire des figures](screenshots/README.md) distingue quatre régénérations rétrospectives des phases 03–05 et sept figures de classification. Les 11 PNG sont à 300 dpi et proviennent de calculs ou de rapports identifiés. Aucune capture historique n'est inventée et aucune image DTD brute n'est publiée.

Les rapports contiennent les versions logicielles, la graine 42, les paramètres des estimateurs, l'ordre des classes, l'audit des données et les empreintes des sources. Le modèle sélectionné et le marqueur d'évaluation restent sous `data/models/06_classification/`, ignoré par Git. `.gitattributes` conserve les nouveaux rapports JSON en LF pour stabiliser leurs empreintes lors des extractions Git sous Windows.

Les commandes initiales, dans l'ordre, étaient :

```powershell
& .\.venv\Scripts\python.exe -m scripts.classify_textures --stage validation
& .\.venv\Scripts\python.exe -m scripts.classify_textures --stage test
```

**Ces étapes ont déjà été exécutées.** Le programme refuse l'écrasement des rapports et une seconde tentative sur Test. Ne pas supprimer le marqueur pour reproduire les figures : leur génération ne nécessite ni le modèle local ni un nouvel accès prédictif à Test. Une reproduction de la sélection peut être menée dans une copie isolée du commit du protocole, avec le même CSV et les mêmes dépendances, en exécutant uniquement l'étape Validation. Les rapports publiés restent intacts.

## Limites

- Une seule séparation et de petits effectifs : pas d'intervalle de confiance, de test de significativité ou de conclusion de généralisation hors DTD.
- Les doublons exacts sont séparés ; les quasi-doublons, copies réencodées et sources physiques communes ne sont pas détectés.
- Les 72 descripteurs globaux dépendent de la quantification et de l'orientation. Certaines colonnes diagonales sont redondantes du fait des décalages arrondis ; aucune sélection de caractéristiques n'est ajoutée.
- DTD décrit des attributs perceptifs de texture, pas des identités de matériaux physiques.
- Aucun CNN, API ou Streamlit n'est développé. Les seules nouvelles capacités sont la comparaison des deux familles, les évaluations séparées et les figures reproductibles.

La suite de tests vérifie le scaler Train uniquement, les rôles des partitions, l'exclusion des métadonnées, les métriques analytiques, la reproductibilité et le verrou d'évaluation unique. Les tests des figures contrôlent la résolution, les empreintes et l'absence d'appel à `fit` ou `predict` lors du rendu.
