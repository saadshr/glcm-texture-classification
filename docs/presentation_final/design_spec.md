<!-- ppt-master-schema: design-spec/v1 -->
# GLCM ENSAM - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | GLCM ENSAM |
| Canvas Format | PPT 16:9, 1280 × 720 |
| Page Count | 18 |
| Primary Language | fr-FR |
| Target Audience | Pr. Hammouch et étudiants ingénieurs ENSAM Rabat |
| Communication Intent | Expliquer prioritairement le mécanisme GLCM puis rendre compte des résultats et limites. |
| Desired Audience Outcome | Savoir suivre le comptage des paires et la construction des 72 caractéristiques. |
| Core Message / Ask / Action | Les relations entre intensités produisent une description interprétable, de portée limitée. |
| Delivery Context | Soutenance orale de 10–15 minutes, cible environ 14 minutes. |
| Artifact Afterlife | PPTX éditable, PDF et sources pour relecture. |
| Reading Mode | presentation |
| Content Strategy | Ordre des 18 diapositives imposé ; notes pour détails et nuances. |
| Design Style | Éditorial scientifique sobre bleu/blanc/gris ; matrices et images comme preuves. |
| AI Image Acquisition Path | not applicable |
| Generation Mode | continuous |
| Spec Refinement | disabled |
| Speaker Notes | enabled — demande utilisateur et workflow par défaut |
| Custom Animations | disabled — aucune animation utile demandée |
| Narration Audio | disabled — non demandée |
| Created Date | 2026-12-02 |

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | PPT 16:9 |
| Dimensions | 1280 × 720 |
| viewBox | `0 0 1280 720` |
| Margins | 56 px |
| Content Area | 1168 × 570 |

## III. Visual Theme

### Theme Style

- **Mode**: custom
- **Mode Behavior**: Progression pédagogique imposée : voir, compter, décrire, classifier, discuter.
- **Visual style**: custom
- **Visual Style Behavior**: Éditorial technique sobre, images authentiques et schémas de cellules ; aucune décoration superflue.
- **Theme**: Relations de voisinage et matrices.
- **Tone**: Scientifique et pédagogique.

### Color Scheme

| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FFFFFF | Background |
| Secondary background | #EAF0F6 | Secondary background |
| Primary | #142D45 | Primary |
| Accent | #245DB3 | Accent |
| Secondary accent | #26788A | Secondary accent |
| Body text | #172D43 | Body text |
| Secondary text | #526475 | Secondary text |
| Divider | #CED9E3 | Divider |

## IV. Typography System

### Font Plan

| Role | Character (Reference) | Primary | English if non-English | Fallback tail |
| --- | --- | --- | --- | --- |
| Title | Sans serif lisible | Arial | Arial | sans-serif |
| Body | Sans serif | Arial | Arial | sans-serif |
| Code | Monospace | Consolas | Consolas | monospace |

- **Title stack**: Arial
- **Body stack**: Arial
- **Code stack**: Consolas

### Font Size Hierarchy

| Purpose | Anchor Size (px) |
| --- | ---: |
| Body | 28 |
| Title | 40 |
| Subtitle | 28 |
| Annotation | 20 |
| Code | 23 |
| Footer | 15 |
| Data | 22 |
| Display | 64 |
| Lead | 32 |

## V. Layout Principles

### Deck-wide Direction

- **Hierarchy direction**: Message, preuve visuelle, interprétation.
- **Composition tendency**: Alterner comparaisons, schémas, matrices et résultats.
- **Cross-page continuity**: Même exemple de voisinage et mêmes conventions.
- **Spacing posture**: Aéré ; détails dans les notes.
- **Spacing anchors**: 56, 24, 40, 0, 36 px.

## VI. Icon Usage Specification

- **Primary bundled library**: none

| Icon Path | Suitable Scenarios |
| --- | --- |

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| texture_train_banded.png | 640 × 480 | 1.3333 | Preuve du projet | Image | Comparaison proportionnelle lisible | no-crop | user | Existing | data/raw/dtd/images/banded/banded_0005.jpg | none | evidence |
| texture_train_chequered.png | 481 × 481 | 1.0000 | Preuve du projet | Image | Comparaison proportionnelle lisible | no-crop | user | Existing | data/raw/dtd/images/chequered/chequered_0043.jpg | none | evidence |
| texture_train_knitted.png | 639 × 422 | 1.5142 | Preuve du projet | Image | Comparaison proportionnelle lisible | no-crop | user | Existing | data/raw/dtd/images/knitted/knitted_0085.jpg | none | evidence |
| exemple_rgb.png | 639 × 422 | 1.5142 | Preuve du projet | Image | Comparaison proportionnelle lisible | no-crop | user | Existing | data/raw/dtd/images/knitted/knitted_0085.jpg | none | evidence |
| exemple_gris.png | 639 × 422 | 1.5142 | Preuve du projet | Image | Comparaison proportionnelle lisible | no-crop | user | Existing | data/raw/dtd/images/knitted/knitted_0085.jpg | none | evidence |
| exemple_quantifie.png | 639 × 422 | 1.5142 | Preuve du projet | Image | Comparaison proportionnelle lisible | no-crop | user | Existing | data/raw/dtd/images/knitted/knitted_0085.jpg | none | evidence |
| texture_train_cracked.png | 640 × 480 | 1.3333 | Preuve du projet | Image | Comparaison proportionnelle lisible | no-crop | user | Existing | data/raw/dtd/images/cracked/cracked_0047.jpg | none | evidence |
| ensam.png | 288 × 289 | 0.9965 | Preuve du projet | Image | Comparaison proportionnelle lisible | no-crop | user | Existing | rapport/logos/EnsamLogoSVGSansBg.png | none | evidence |
| streamlit_dashboard.png | 1920 × 1113 | 1.7251 | Preuve du projet | Image | Comparaison proportionnelle lisible | no-crop | user | Existing | docs/screenshots/09_streamlit/01_dashboard.png | none | evidence |

## IX. Content Outline

### Part 1: Présentation ENSAM — ordre imposé

#### Slide 01 - Classification d’images numériques par GLCM

- **Audience move**: Comprendre l’étape 1 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Classification d’images numériques par GLCM
- **Core message**: Décrire les relations entre pixels pour reconnaître des textures.
- **Content**: Titre ; auteurs ; encadrant ; ENSAM Rabat ; INDIA ; année 2026–2027 ; jeudi 3 décembre 2026.

#### Slide 02 - Contexte et problématique

- **Audience move**: Comprendre l’étape 2 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Contexte et problématique
- **Core message**: Transformer une organisation visuelle en une représentation numérique.
- **Content**: Texture = organisation de motifs ; usages en reconnaissance visuelle et inspection ; difficulté de représentation ; exemples Train.

#### Slide 03 - Objectifs et démarche

- **Audience move**: Comprendre l’étape 3 et son rôle dans le pipeline.
- **Relationships**: order des étapes du pipeline.
- **Title**: Objectifs et démarche
- **Core message**: Comprendre la méthode, l’implémenter et la démontrer.
- **Content**: Comprendre et implémenter GLCM ; extraire les caractéristiques ; classifier ; interface Streamlit ; pipeline complet.

#### Slide 04 - Le dataset DTD : huit classes de textures

- **Audience move**: Comprendre l’étape 4 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Le dataset DTD : huit classes de textures
- **Core message**: 944 contenus uniques, trois partitions conservées.
- **Content**: DTD Oxford VGG ; huit classes ; 960 références ; 944 uniques ; 315/315/314 ; dotted 104, autres 120 ; doublons SHA-256.
- **Visualization**: distribution-classes : effectifs par catégorie, barres horizontales.
- **Native-ready**: distribution-classes=yes

#### Slide 05 - Pipeline de prétraitement

- **Audience move**: Comprendre l’étape 5 et son rôle dans le pipeline.
- **Relationships**: order des étapes du pipeline.
- **Title**: Pipeline de prétraitement
- **Core message**: Une même image, trois représentations complémentaires.
- **Content**: Chargement OpenCV BGR ; affichage RGB ; gris ; quantification ; même image Train.

#### Slide 06 - Conversion RGB vers niveaux de gris

- **Audience move**: Comprendre l’étape 6 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Conversion RGB vers niveaux de gris
- **Core message**: Trois canaux couleur deviennent une intensité par pixel.
- **Content**: Trois canaux vers une intensité uint8 ; Gray = 0.299R + 0.587G + 0.114B ; cvtColor BGR2GRAY.

#### Slide 07 - Quantification à 16 niveaux

- **Audience move**: Comprendre l’étape 7 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Quantification à 16 niveaux
- **Core message**: 16 niveaux suffisent à construire une GLCM de 16 × 16 cases.
- **Content**: 256 vers 16 ; Q = floor(Gray/16) ; gray // 16 ; 16×16 cases ; affichage fixe.

#### Slide 08 - Principe de la matrice de cooccurrence

- **Audience move**: Comprendre l’étape 8 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Principe de la matrice de cooccurrence
- **Core message**: La GLCM compte des couples d’intensités à un déplacement fixé.
- **Content**: Couples de pixels ; distance et direction ; exemple synthétique 4×4 ; GLCM16×16.
- **Visualization**: Grilles spatiales et matrices numériques pédagogiques ; objets mathématiques, pas un tableau de données métier.

#### Slide 09 - Calcul de la GLCM : exemple et code

- **Audience move**: Comprendre l’étape 9 et son rôle dans le pipeline.
- **Relationships**: order des étapes du pipeline.
- **Title**: Calcul de la GLCM : exemple et code
- **Core message**: Chaque paire valide incrémente une case C(i,j).
- **Content**: Référence i ; voisin j ; C[i,j]+=1 ; 12 paires valides ; C(0,1)=2 ; bloc actif.
- **Visualization**: Grilles spatiales et matrices numériques pédagogiques ; objets mathématiques, pas un tableau de données métier.

#### Slide 10 - Directions et distances

- **Audience move**: Comprendre l’étape 10 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Directions et distances
- **Core message**: Le déplacement définit la relation spatiale observée.
- **Content**: Angles 0/45/90/135 ; distances1/2/3 ; ligne vers bas ; arrondis ; diagonales d1/d2 identiques.

#### Slide 11 - Symétrisation et normalisation

- **Audience move**: Comprendre l’étape 11 et son rôle dans le pipeline.
- **Relationships**: order des étapes du pipeline.
- **Title**: Symétrisation et normalisation
- **Core message**: Des comptes orientés à une distribution symétrique de probabilités.
- **Content**: C orientée ; S=C+C^T ; P=S/sum(S) ; 12→24→1 ; comptes diagonaux doublés.
- **Visualization**: Grilles spatiales et matrices numériques pédagogiques ; objets mathématiques, pas un tableau de données métier.

#### Slide 12 - Extraction des six descripteurs

- **Audience move**: Comprendre l’étape 12 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Extraction des six descripteurs
- **Core message**: Six statistiques décrivent chaque matrice normalisée.
- **Content**: ASM, contraste, corrélation, variance marginale lignes, IDM, entropie base2 ; conventions numériques.

#### Slide 13 - Un vecteur final de 72 caractéristiques

- **Audience move**: Comprendre l’étape 13 et son rôle dans le pipeline.
- **Relationships**: order des étapes du pipeline.
- **Title**: Un vecteur final de 72 caractéristiques
- **Core message**: Douze configurations, six descripteurs : aucun moyennage.
- **Content**: 6×3×4=72 ; tenseur3×4×6 ; ravel C ; ordre distance-angle-descripteur ; noms stables.

#### Slide 14 - Classification et protocole expérimental

- **Audience move**: Comprendre l’étape 14 et son rôle dans le pipeline.
- **Relationships**: order des étapes du pipeline.
- **Title**: Classification et protocole expérimental
- **Core message**: Apprendre sur Train, choisir sur Validation, réserver Test.
- **Content**: Train315 ; Validation315 ; Test314 ; SVM RBF StandardScaler ; RF ; C100 gamma.01 ; métriques macro ; aucun refit Train+Validation.

#### Slide 15 - Résultats principaux à huit classes

- **Audience move**: Comprendre l’étape 15 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Résultats principaux à huit classes
- **Core message**: Le SVM reconnaît 168 images sur 314 dans le Test historique.
- **Content**: Référence huit classes ; Test53,50% ; F1macro52,91% ; 168/314 ; matrice historique ; confusions mesurées.
- **Visualization**: Heatmap de confusion historique ; représentation matricielle non disponible en chart natif ; formes éditables.
- **Native-ready**: confusion=no

#### Slide 16 - Expérience complémentaire à quatre classes

- **Audience move**: Comprendre l’étape 16 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Expérience complémentaire à quatre classes
- **Core message**: Une tâche restreinte, utile pour discuter les limites.
- **Content**: Quatre classes knitted/cracked/striped/fibrous ; 160/160 ; SVM62,50% ; F1macro62,86% ;100/160 ; tâches non comparables ; seuil70 non atteint ; Validation secondaire.
- **Visualization**: Heatmap de confusion historique ; représentation matricielle non disponible en chart natif ; formes éditables.
- **Native-ready**: confusion=no

#### Slide 17 - Application Streamlit

- **Audience move**: Comprendre l’étape 17 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Application Streamlit
- **Core message**: Une interface pédagogique relie les étapes du pipeline.
- **Content**: Huit pages ; deux captures réelles ; réutilisation package ; inférence historique disponible sous conditions ; pas entraînement.

#### Slide 18 - Limites, conclusion et perspectives

- **Audience move**: Comprendre l’étape 18 et son rôle dans le pipeline.
- **Relationships**: contrast des représentations et résultats ; membership des notions présentées.
- **Title**: Limites, conclusion et perspectives
- **Core message**: Un pipeline interprétable, des performances modérées et des limites explicites.
- **Content**: Couleur ; quantification ; effectifs ; similarités ; orientation/échelle ; statistiques globales ; redondance ; perspectives non évaluées.

## X. Speaker Notes Requirements

- **Generation**: enabled
- **Filename**: match each SVG filename under `notes/`
- **Content**: Expliquer le mécanisme et les limites, sans inventer de résultat ; sources du dépôt uniquement.
- **Total duration**: Environ 14 minutes, à ajuster en répétition.
- **Notes style**: Français oral académique.
- **Presentation purpose**: Comprendre la GLCM et discuter honnêtement les résultats.
