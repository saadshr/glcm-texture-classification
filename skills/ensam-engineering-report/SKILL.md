---
name: ensam-engineering-report
description: "Préparer, mettre en forme et vérifier un rapport d'ingénierie ENSAM en français à partir du template fourni et de preuves techniques existantes ; produire les sources LaTeX et un PDF contrôlé."
---

# Rapport d'ingénierie ENSAM

Utiliser ce skill pour une rédaction ou mise en forme universitaire fondée sur un modèle ENSAM effectivement fourni. Il ne certifie pas la conformité institutionnelle et n'impose pas de structure PFE à un mini-projet.

## Sources qui commandent les décisions

- Lire le template, sa classe, sa couverture et, lorsqu'il existe réellement, le guide officiel associé. Inspecter au moins une page PDF rendue. Un chemin cité dans un README ne prouve pas que le guide est disponible.
- Distinguer les règles du modèle, les informations fournies par les étudiants et les choix éditoriaux. Documenter les adaptations. Voir [le profil du modèle Rabat inspecté](references/modele_rabat.md) lorsqu'il s'agit de cette famille de template.
- Reprendre exactement noms, filière, établissement et année validés. Ne pas compléter le prénom d'un encadrant, un jury, une entreprise, une date, un logo, une signature ou des contributions individuelles par supposition. Une information nécessaire absente porte la mention « À compléter ».
- Pour un rapport commun, produire une seule couverture et un seul récit scientifique avec tous les auteurs confirmés ; ne pas inventer une répartition des tâches.

## Rapport scientifique

Partir des sources et résultats du projet, pas de valeurs attendues. Associer les résultats aux rapports existants et conserver les limites, résultats négatifs et distinctions entre entraînement, validation et test. Ne pas entraîner, prédire, modifier des partitions ou recalculer des indicateurs historiques pour remplir le rapport, sauf demande expérimentale distincte et autorisée.

Les exemples explicatifs peuvent être synthétiques à condition de l'indiquer et de conserver leur script. Les figures existantes sont référencées avec leur provenance ; une capture applicative doit provenir d'une interface réelle. Une hypothèse n'est pas une explication causalement mesurée.

## LaTeX et qualité du PDF

Les références publiques utiles et leurs limites sont décrites dans [sources et pratiques](references/sources_pratiques.md). Vérifier la source réelle des références bibliographiques avant de produire du BibTeX ; ne pas inventer DOI, pagination ou auteurs.

Réutiliser la classe et les logos authentiques du template en protégeant les fichiers sources. Adapter le titre du document au travail réel : un mini-projet ne devient pas un PFE ou une délivrance de diplôme par copie du modèle.

Séparer métadonnées, chapitres, bibliographie et tableaux générés. Utiliser les outils déjà installés ; éviter le shell-escape et l'installation automatique de paquets lorsqu'ils ne sont pas nécessaires. Conserver une commande de compilation reproductible et les fichiers auxiliaires dans un dossier local ignoré.

Compiler jusqu'à résolution des références, puis contrôler le texte, les liens, les noms, les citations, les débordements et le rendu visuel des pages. Vérifier couverture, tableaux, équations et figures à leur taille réelle. Une compilation réussie n'est pas une validation visuelle.

## Livraison et Git

Livrer sources, PDF contrôlé, méthode de reproduction et limites administratives restantes. Suivre le workflow Git explicitement choisi par l'utilisateur ; le skill ne donne aucune autorisation supplémentaire de push, fusion ou communication externe. Respecter les données et artefacts historiques protégés du projet.
