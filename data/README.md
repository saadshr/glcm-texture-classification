# Données DTD locales

Ce répertoire conserve localement la version officielle Oxford DTD R1.0.1 et les métadonnées pouvant être versionnées pour une expérience sur huit catégories utilisant le partitionnement officiel 1 (Split). Consulter [le plan du jeu de données](../docs/dataset_plan.md) pour les sources, le périmètre scientifique, les limites et les exigences de validation.

**État actuel : expérimentation bloquée.** Toutes les images sont lisibles et les effectifs officiels sont respectés, mais les 960 chemins sélectionnés ne correspondent qu’à 944 empreintes de fichiers distinctes. Huit paires dupliquées se trouvent dans des partitions officielles différentes. Le CSV produit constitue un **audit de l’appartenance aux partitions officielles**, et non un manifeste d’entraînement exempt de fuite de données (Data Leakage). Les fichiers et les partitions d’origine restent inchangés ; chaque paire dupliquée est détaillée dans le rapport d’intégrité JSON. Aucun manifeste exploitable pour l’expérimentation n’est produit tant que les exigences contradictoires portant sur les effectifs, les partitions et le contenu ne sont pas explicitement arbitrées.

## Organisation

```text
data/
  README.md
  downloads/dtd-r1.0.1.tar.gz
  raw/dtd/
    images/<category>/<image>.jpg
    labels/train1.txt ... train10.txt
    labels/val1.txt ... val10.txt
    labels/test1.txt ... test10.txt
    labels/labels_joint_anno.txt
    imdb/imdb.mat
    ... autres fichiers de l’archive d’origine
  metadata/
    dtd_split1_official_audit.csv
    dtd_split1_integrity.json
```

Le jeu de données sélectionné repose sur des références aux images d’origine, sans copies supplémentaires. Les 47 catégories restent intactes dans la version brute ; seules `banded`, `chequered`, `dotted`, `fibrous`, `knitted`, `woven`, `cracked` et `striped` figurent dans le manifeste de sélection.

## Préparation dans un environnement vierge sous Windows

Exécuter PowerShell depuis la racine du dépôt. Python et Pillow doivent être déjà disponibles ; cette procédure n’installe aucune dépendance. Vérifier l’espace disque avant le téléchargement : prévoir au moins 3 GiB pour l’archive, l’extraction et une marge de sécurité.

```powershell
Get-PSDrive -Name C
python -c "import PIL; print(PIL.__version__)"
```

Pour un nouveau téléchargement, refuser de remplacer une archive complète ou un fichier partiel existant :

```powershell
New-Item -ItemType Directory -Path data/downloads -Force | Out-Null
if ((Test-Path data/downloads/dtd-r1.0.1.tar.gz) -or
    (Test-Path data/downloads/dtd-r1.0.1.tar.gz.part)) {
    throw 'Archive or partial download already exists; inspect before proceeding.'
}
curl.exe --location --fail --show-error --output data/downloads/dtd-r1.0.1.tar.gz.part https://www.robots.ox.ac.uk/~vgg/data/dtd/download/dtd-r1.0.1.tar.gz
if ($LASTEXITCODE -ne 0) { throw 'Download failed; retain the partial file for inspection.' }
Rename-Item -LiteralPath data/downloads/dtd-r1.0.1.tar.gz.part -NewName dtd-r1.0.1.tar.gz
python scripts/prepare_dtd.py --extract
if ($LASTEXITCODE -ne 0) { throw 'Preparation failed; inspect the error and partial outputs.' }
```

L’URL officielle redirige vers un autre serveur d’Oxford. Suivre cette redirection sans lui substituer un miroir. Après inspection d’un fichier `.part` interrompu, reprendre explicitement le téléchargement avec `curl.exe --continue-at -`, en conservant la même URL officielle et le même chemin de sortie. Ne renommer le fichier qu’après la réussite de curl.

Le script de préparation valide l’intégrité gzip avant l’extraction, compare chaque fichier extrait à l’archive et décode intégralement toutes les images. Il n’écrase jamais une extraction existante ni des fichiers de métadonnées déjà présents. Il n’effectue aucune transformation d’image. Si l’extraction existe déjà, omettre `--extract` ; les chemins de sortie des métadonnées doivent néanmoins être libres. Pour reproduire la préparation sans supprimer de fichiers, utiliser une copie de travail Git distincte (Checkout) et comparer les empreintes des CSV. Le code de sortie 2 signale précisément la présence de contenus dupliqués entre partitions : examiner l’audit et le rapport plutôt que de considérer la préparation comme réussie.

## Métadonnées

Les champs du CSV sont `relative_image_path,class_label,split,width,height`. Les chemins d’images utilisent des barres obliques et sont relatifs à la racine du dépôt, et non à ce répertoire. Les résoudre depuis la racine, quel que soit le répertoire de travail de l’appelant.

L’appartenance aux partitions provient exclusivement de `train1.txt`, `val1.txt` et `test1.txt` ; `val1` devient l’étiquette CSV `validation`. Les effectifs vérifiés sont de 40 chemins par classe et par partition, soit 320 par partition et 960 au total. Le script rejette les incohérences d’effectifs, les chevauchements de chemins et les images manquantes. Les images identiques octet par octet présentes dans des partitions différentes bloquent la création de `dtd_split1_manifest.csv` ; le script écrit à la place `dtd_split1_official_audit.csv` et un rapport signalant le blocage. Le JSON consigne les effectifs mesurés, tous les groupes de doublons, les URL sources, les empreintes SHA-256, les tailles en octets, les plages de dimensions, les versions logicielles et les contrôles d’intégrité.

## Protection Git et droits

Le `.gitignore` racine ignore par défaut les sous-répertoires de données, tout en autorisant ce README et les métadonnées CSV/JSON sous `data/metadata/`. Les archives téléchargées, les images brutes, les téléchargements temporaires et les futures données générées restent locaux. Ne pas forcer l’ajout de fichiers ignorés ni téléverser les images du jeu de données sur GitHub. Conserver le code, la documentation et les métadonnées sous une forme pouvant être versionnée lors d’un futur commit autorisé.

Oxford met DTD à disposition à des fins de recherche. La licence logicielle du projet ne couvre pas les images sources. Préserver les annotations et la documentation d’origine et citer *Describing Textures in the Wild* (Cimpoi et al., CVPR 2014). La préparation ne comprend ni calcul de GLCM ni entraînement de modèle.
