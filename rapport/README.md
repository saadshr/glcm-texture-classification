# Rapport de mini-projet ENSAM — GLCM

Rapport commun de **Saad Sahraoui et Hassna Aitiaz**, encadré par **Pr. Hammouch**, ENSAM Rabat, filière INDIA, année 2026–2027.

- [PDF final](rapport_glcm.pdf)
- [Source maître](main.tex)
- [Métadonnées](metadonnees.tex)
- [Bibliographie](references.bib)
- [Contrôles de livraison](verification_livraison.json)

## Compiler

Depuis la racine du dépôt, avec Python 3.12 et une installation XeLaTeX/BibTeX disponible dans le `PATH` :

```powershell
python rapport/compiler.py --verifier-seulement
python rapport/compiler.py
```

Le script utilise XeLaTeX, BibTeX puis les passes nécessaires à la stabilisation des références, du sommaire et des listes (trois à six passes XeLaTeX au total). Il échoue si la pagination ne converge pas. L'installation automatique de paquets et le `shell-escape` sont désactivés. Les auxiliaires et journaux restent dans `data/generated/rapport_glcm/`, ignoré par Git. Le PDF validé est copié dans `rapport/rapport_glcm.pdf`. Ce fichier de livraison peut être régénéré ; aucune donnée scientifique n'est écrasée. Une autorisation système peut être nécessaire pour l'accès de MiKTeX à sa configuration utilisateur sous Windows.

Les polices du modèle sont Times New Roman, Arial et Consolas. La classe emploie notamment `fontspec`, `polyglossia` (français/anglais), `setspace`, `amsmath`, `graphicx`, `caption`, `booktabs`, `tabularx`, `longtable`, `xcolor`, `listings`, `titlesec`, `fancyhdr`, `geometry` et `hyperref`. Ces composants étaient déjà présents sur la machine de production. Une machine sans ces paquets ou polices doit préparer son environnement LaTeX avant compilation.

## Organisation

```text
rapport/
  main.tex                 document maître
  rapport.cls              classe adaptée au mini-projet
  metadonnees.tex           informations confirmées
  chapitres/               préliminaires, quatre chapitres, conclusion, annexes
  references.bib           références scientifiques et documentations primaires
  logos/                   logos copiés du modèle fourni
  template/                sources originales du modèle et inventaire SHA-256
  compiler.py              compilation et vérification documentaire
  verification_livraison.json
  rapport_glcm.pdf
```

Les **19 figures** sont référencées directement depuis `docs/audit_final/rapport/` ; elles ne sont pas dupliquées. Leur [manifeste](../docs/audit_final/manifest_figures.json) conserve sources, dimensions et empreintes. Chaque figure et chaque tableau du rapport possède une légende numérotée et une référence dans le texte. Les exemples Python sont documentaires ; le compilateur ne les exécute pas.

## Modèle ENSAM et adaptations

La référence est le dossier `template_ENSAM_complet` fourni par les étudiants. Son chemin d'origine et ses empreintes sont consignés dans [provenance_template.json](provenance_template.json). **45 fichiers sources et ressources** sont copiés sans modification sous `template/`, avec un [inventaire](template/inventaire_sources.json). Les deux PDF d'exemple du modèle sont omis pour éviter de versionner un rapport tiers et un document de près de 14 Mo. Le fichier `rapport_original.cls` conserve aussi la classe initialement inspectée.

Le fichier `.gitattributes` empêche la conversion des fins de ligne des copies originales : leurs empreintes restent vérifiables après clonage. Les espaces finaux présents dans la classe d'origine sont conservés volontairement, sans nettoyage du modèle.

La classe du rapport conserve les logos authentiques, Times New Roman, les marges A4 (gauche/droite 2,5 cm, haut 2 cm, bas 3,5 cm), les en-têtes/pieds et l'organisation en chapitres. Elle adapte la couverture PFE au **mini-projet**, remplace les champs non pertinents et ajoute les résumés français/anglais demandés. L'interligne 1,5 est explicite. Le sommaire utilise le mécanisme LaTeX standard, sans `tocloft` absent de l'environnement ; `amsmath` suffit aux équations et remplace le besoin de `mathtools`. Les exemples utilisent `listings`, sans exécution externe.

Le README original annonce une licence MIT et mentionne un guide institutionnel qui n'est **pas présent** dans le dossier fourni. La provenance est conservée ; aucune certification institutionnelle supplémentaire n'est affirmée. **Pr. Hammouch assure l'encadrement et le jury**, selon la confirmation des étudiants. La date de présentation est fixée au **jeudi 3 décembre 2026** ; aucun horaire, aucune durée ni aucun autre membre du jury n'est inventé. Le titre officiel est **GLCM-Based Texture Classification**, accompagné de sa traduction française ; la filière est **INDIA — Ingénierie Numérique en Data Science, IA & Santé Digitale**. Les auteurs doivent relire les remerciements et valider le fond avant remise.

## Provenance scientifique et limites

Le rapport cite les manifestes et rapports JSON/CSV des phases 06–08 et les fonctions du package. Les valeurs sont transcrites et arrondies pour l'affichage ; aucun indicateur historique n'est recalculé. La référence principale reste **53,50 % d'accuracy et 52,91 % de F1 macro sur Test à huit classes**. Les **62,50 % et 62,86 % sur Validation à quatre classes** sont un contrôle de développement sur un autre problème ; le seuil de 70 % n'a pas été atteint.

Le fichier [sources_resultats.json](sources_resultats.json) relie les tableaux numériques à leurs sources et conserve leurs SHA-256 ; le compilateur vérifie aussi ces empreintes.

L'[audit final du rapport](audit/rapport_audit_final.md) fournit le bilan, les corrections et la liste de validation. Le recoupement des tableaux se reproduit avec `python rapport/audit/verifier.py` : il compare les valeurs archivées aux lignes LaTeX et vérifie les exemples synthétiques, sans entraînement, image DTD ni prédiction historique. La [trace CSV](audit/metriques_verifiees.csv) et les [contrôles JSON](audit/controles_scientifiques.json) conservent ses résultats. Toute recompilation exige de renouveler l'inspection visuelle et l'empreinte de livraison.

La compilation ne charge ni image DTD, ni CSV de caractéristiques, ni modèle. Elle vérifie les empreintes des figures et du modèle documentaire. Les propriétés mathématiques, constats mesurés et hypothèses non testées sont distingués. Les références bibliographiques proviennent des publications originales et documentations officielles ; aucune pagination ou référence n'est inventée.

## Contrôler le rendu

```powershell
pdfinfo rapport/rapport_glcm.pdf
pdftoppm -r 100 -png rapport/rapport_glcm.pdf data/generated/rapport_glcm/page
```

Inspecter les pages rendues, surtout couverture, sommaire, équations, tableaux, figures, bibliographie et annexes. Le script refuse la livraison en présence de références non résolues ou de débordements `Overfull`. Les contrôles textuels et visuels de la livraison sont consignés dans `verification_livraison.json`.

## Skill personnel

Le skill réutilisable [ensam-engineering-report](../skills/ensam-engineering-report/SKILL.md) contient les règles générales, le profil observé du modèle et les sources de bonnes pratiques. Les noms des étudiants et résultats GLCM restent dans ce rapport. Le skill installé personnellement est identique à cette copie versionnée ; son installation n'écrase aucun skill préexistant.
