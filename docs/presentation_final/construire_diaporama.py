"""Sources SVG éditables pour PPT Master ; aucune expérience ML exécutée."""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT/'sources_verifiees.json').read_text(encoding='utf-8'))
NAVY='#142D45'; BLUE='#245DB3'; INK='#172D43'; GRAY='#526475'
LIGHT='#EAF0F6'; LINE='#CED9E3'; WHITE='#FFFFFF'; PALE='#F6F8FB'; TEAL='#26788A'
TITLES = [
 'Classification d’images numériques par GLCM',
 'Contexte et problématique', 'Objectifs et démarche', 'Le dataset DTD : huit classes de textures',
 'Pipeline de prétraitement', 'Conversion RGB vers niveaux de gris',
 'Quantification à 16 niveaux', 'Principe de la matrice de cooccurrence',
 'Calcul de la GLCM : exemple et code', 'Directions et distances',
 'Symétrisation et normalisation', 'Extraction des six descripteurs',
 'Un vecteur final de 72 caractéristiques', 'Classification et protocole expérimental',
 'Résultats principaux à huit classes', 'Expérience complémentaire à quatre classes',
 'Application Streamlit', 'Limites, conclusion et perspectives']

MESSAGES = [
 'Décrire les relations entre pixels pour reconnaître des textures.',
 'Transformer une organisation visuelle en une représentation numérique.',
 'Comprendre la méthode, l’implémenter et la démontrer.',
 '944 contenus uniques, trois partitions conservées.',
 'Une même image, trois représentations complémentaires.',
 'Trois canaux couleur deviennent une intensité par pixel.',
 '16 niveaux suffisent à construire une GLCM de 16 × 16 cases.',
 'La GLCM compte des couples d’intensités à un déplacement fixé.',
 'Chaque paire valide incrémente une case C(i,j).',
 'Le déplacement définit la relation spatiale observée.',
 'Des comptes orientés à une distribution symétrique de probabilités.',
 'Six statistiques décrivent chaque matrice normalisée.',
 'Douze configurations, six descripteurs : aucun moyennage.',
 'Apprendre sur Train, choisir sur Validation, réserver Test.',
 'Le SVM reconnaît 168 images sur 314 dans le Test historique.',
 'Une tâche restreinte, utile pour discuter les limites.',
 'Une interface pédagogique relie les étapes du pipeline.',
 'Un pipeline interprétable, des performances modérées et des limites explicites.']

NOTES = [
 'Nous sommes Saad Sahraoui et Hassna Aitiaz, en filière INDIA à l’ENSAM Rabat. Sous l’encadrement du professeur Hammouch, nous avons réalisé un pipeline de classification de textures par matrices de cooccurrence. L’objectif de cette soutenance est surtout d’expliquer comment les relations entre pixels deviennent des caractéristiques numériques.',
 'Une texture désigne ici une organisation locale d’intensités ou de motifs, par exemple des bandes, un damier, un tricot ou des fissures. Ces photographies sont des aperçus de Train issus du DTD, et non des résultats de prédiction. La difficulté est de représenter numériquement ces motifs malgré les variations de vue, d’éclairage et d’échelle. Nous cherchons une description statistique interprétable qui permette ensuite la classification.',
 'Notre démarche comporte quatre objectifs : comprendre et implémenter la GLCM, extraire ses six descripteurs, comparer les classifieurs et développer une interface pédagogique. Le pipeline transforme une image en niveaux de gris, quantifie les intensités, construit douze GLCM puis un vecteur de soixante-douze valeurs. Les résultats sont conservés dans des rapports reproductibles et présentés par l’application.',
 'Nous utilisons un sous-ensemble du Describable Textures Dataset de l’équipe Oxford VGG. Huit catégories sont sélectionnées. L’audit initial portait sur neuf cent soixante chemins, mais les empreintes SHA-256 révélaient seize paires de contenus identiques dans dotted, dont huit traversaient plusieurs partitions officielles. Un manifeste expérimental dérivé conserve neuf cent quarante-quatre contenus uniques : trois cent quinze Train, trois cent quinze Validation et trois cent quatorze Test. Les annotations officielles restent intactes. Le manifeste propre ne partage aucune empreinte entre partitions ; ce contrôle ne prouve pas l’absence de quasi-doublons visuels.',
 'Le chargement OpenCV fournit une image BGR uint8. L’ordre des canaux est explicite : le passage en RGB sert à l’affichage, tandis que le gris est calculé avec le code de conversion adapté. Les trois vues montrent le même exemple Train, sans changement de l’image officielle. La quantification réduit les intensités à des indices de zéro à quinze. Pour afficher ces indices, nous utilisons une échelle de gris ; cet affichage ne modifie pas les valeurs utilisées dans la GLCM.',
 'Une image couleur possède trois canaux. OpenCV combine rouge, vert et bleu suivant la relation pondérée affichée, avec les arrondis propres à sa conversion uint8. Le vert contribue davantage à la luminance. Notre fonction to_grayscale appelle cvtColor en respectant l’ordre BGR ou RGB. Le code montré est fidèle à ce chemin. Cette réduction facilite une description de texture fondée sur les intensités, mais supprime l’information chromatique ; nous n’avons pas mesuré par ablation son effet sur l’accuracy.',
 'La quantification est déterministe et indépendante de l’étendue des valeurs de chaque image : le niveau de gris entier est divisé par seize. Les valeurs de zéro à quinze deviennent le niveau zéro ; de seize à trente et un, le niveau un ; deux cent cinquante-cinq devient quinze. Le nombre de cases d’une GLCM passe de deux cent cinquante-six au carré à seize au carré, soit deux cent cinquante-six cases. C’est un compromis de représentation, pas la preuve que seize niveaux est optimal. Les aperçus sont affichés avec une échelle fixe.',
 'La GLCM répond à la question suivante : à une distance et une direction données, combien de fois un pixel de niveau i possède-t-il un voisin de niveau j ? L’exemple synthétique quatre par quatre vient de l’audit du projet. Il n’est pas une image DTD. Pour une distance de un et un angle nul, on regarde le pixel immédiatement à droite. Le couple zéro, un est par exemple observé entre les deuxième et troisième pixels de la première ligne. Dans notre pipeline, les seize niveaux possibles donnent toujours une matrice seize par seize, même si cet exemple n’utilise que quatre niveaux.',
 'On parcourt chaque pixel qui possède un voisin valide, sans bouclage aux bords. L’indice de ligne de C est le niveau du pixel de référence ; l’indice de colonne est celui du voisin. Le code montre seulement le comptage orienté horizontal à distance un. Sur une grille quatre par quatre, il existe quatre lignes de trois paires, soit douze couples. Le couple zéro vers un apparaît deux fois, donc C zéro un vaut deux. La matrice affichée ne montre que son bloc actif zéro à trois ; les autres cases de la matrice seize par seize sont nulles.',
 'Les coordonnées d’image augmentent vers le bas pour les lignes. Dans scikit-image, à distance un, zéro degré signifie droite, quarante-cinq degrés bas-droite, quatre-vingt-dix degrés bas, et cent trente-cinq degrés bas-gauche. Les décalages entiers résultent de l’arrondi de d sinus theta et d cosinus theta. Cela crée une redondance structurelle : aux angles diagonaux, les distances un et deux donnent le même déplacement. La phase sept l’a vérifiée exactement sur Train et Validation, sans consulter les caractéristiques Test. Les distances trois diagonales donnent deux, plus ou moins deux. Les paramètres sont fixés dans le projet ; leur optimalité n’a pas été établie par une ablation.',
 'La matrice orientée C conserve l’ordre des deux niveaux. Le paramètre symmetric vrai ajoute sa transposée : S égale C plus C transposée. Cela double aussi les comptes diagonaux, ce qui est normal. Ici la somme de C vaut douze et celle de S vingt-quatre. La normalisation divise chaque case de S par vingt-quatre ; P est symétrique et sa somme vaut un. Par exemple, la case deux deux passe de deux à quatre puis à quatre sur vingt-quatre. Cette transformation est exactement celle utilisée par graycomatrix avec symmetric et normed vrais.',
 'Pour chaque P, nous calculons six descripteurs. L’ASM est la somme des probabilités au carré, et non sa racine appelée énergie. Le contraste pondère les écarts de niveaux au carré. La corrélation mesure la dépendance centrée entre les deux marges ; nous retournons zéro si une marge est constante. La variance est celle de la marge des lignes, centrée sur mu x. L’IDM favorise les couples de niveaux proches. L’entropie en base deux décrit la dispersion ; les probabilités nulles ne contribuent pas. Ces six formules sont implémentées en NumPy et vérifiées par les tests du projet.',
 'Les trois distances et les quatre directions donnent douze matrices normalisées. Chacune produit six valeurs, soit soixante-douze caractéristiques. Le tenseur intermédiaire a la forme trois, quatre, six. L’aplatissement en ordre C parcourt d’abord la distance, puis l’angle, puis les descripteurs ASM, contraste, corrélation, variance, IDM et entropie. Les noms de colonnes rendent cet ordre traçable. Aucun label, chemin ou nom de partition n’est une caractéristique. Le pipeline initial est conservé malgré les douze colonnes diagonalement redondantes identifiées en phase sept.',
 'Le SVM RBF et la forêt aléatoire sont appris exclusivement sur Train. Le StandardScaler est inclus dans le pipeline du SVM et n’est ajusté que sur les observations d’apprentissage ; la forêt n’exige pas de normalisation. En phase six, les hyperparamètres sont comparés sur Validation et le SVM C cent, gamma zéro virgule zéro un est retenu. Test n’a été évalué qu’après cette sélection et n’est jamais réutilisé ici. Les métriques sont accuracy, précision macro, rappel macro et F1 macro, ainsi que balanced accuracy. La phase sept utilise une validation croisée répétée dans Train ; la phase huit compare ses modèles par validation croisée sur Train filtré.',
 'Le résultat principal est celui du SVM sur le Test historique à huit classes : cinquante-trois virgule cinquante pour cent d’accuracy et cinquante-deux virgule quatre-vingt-onze pour cent de F1 macro. Le rapport indique cent soixante-huit prédictions correctes parmi trois cent quatorze. La matrice est une visualisation du JSON historique, sans nouvelle prédiction ni recalcul de métrique. Les lignes représentent les vraies classes et les colonnes les prédictions. Knitted est reconnu dans trente-deux cas sur quarante ; woven seulement dans treize cas sur quarante. Banded vers chequered compte douze confusions, cracked vers fibrous dix. Ce sont des constats observés, sans attribution causale.',
 'L’expérience complémentaire sélectionne knitted, cracked, striped et fibrous selon le F1 moyen et la stabilité des prédictions hors pli sur les seules observations Train. Elle conserve soixante-douze caractéristiques et quarante Train et quarante Validation par classe. Le SVM est choisi sur Train : accuracy moyenne soixante-six virgule quatre-vingt-huit pour cent, contre cinquante-neuf virgule trente-huit pour la forêt. Une seule vérification historique sur Validation donne soixante-deux virgule cinquante pour cent d’accuracy et soixante-deux virgule quatre-vingt-six pour cent de F1 macro, soit cent images correctes sur cent soixante. Le seuil exploratoire de soixante-dix pour cent n’est pas atteint. Validation a déjà servi au développement ; elle n’est pas un test indépendant. Cette tâche restreinte n’est pas directement comparable au résultat Test à huit classes.',
 'GLCM Texture Analyzer est une application Streamlit à huit pages : tableau de bord, dataset, prétraitement, matrices GLCM, caractéristiques, classification, résultats et limites. La capture affichée est une capture réelle déjà conservée dans le projet. L’utilisateur importe une image, observe le gris et la quantification, explore les matrices et les descripteurs, puis peut utiliser le SVM historique si ses artefacts et leurs empreintes sont disponibles. Aucun entraînement automatique n’est lancé. Les scores de décision ne sont pas des probabilités calibrées. Les pages de résultats lisent les rapports historiques. La prédiction interactive reste une démonstration qualitative.',
 'Nous avons implémenté une chaîne complète, interprétable et reproductible, mais ses performances restent modérées. La perte de couleur et la quantification sont des propriétés mathématiques ; leur contribution aux erreurs n’a pas été isolée expérimentalement. Le faible nombre de Train, la variabilité et le recouvrement visuel des classes, la sensibilité aux directions et à l’échelle et l’agrégation globale sont des limites plausibles. La redondance diagonale est, elle, vérifiée. La phase sept a réduit soixante-douze à soixante colonnes et amélioré la moyenne CV, sans améliorer le contrôle Validation : réduire la dimension ne garantit pas un progrès. Les perspectives, non réalisées, sont davantage de données, des descripteurs couleur, des descriptions locales et éventuellement du deep learning dans un autre périmètre. Merci ; nous sommes prêts à répondre aux questions.'
]

CONTENT = [
 'Titre ; auteurs ; encadrant ; ENSAM Rabat ; INDIA ; année 2026–2027 ; jeudi 3 décembre 2026.',
 'Texture = organisation de motifs ; usages en reconnaissance visuelle et inspection ; difficulté de représentation ; exemples Train.',
 'Comprendre et implémenter GLCM ; extraire les caractéristiques ; classifier ; interface Streamlit ; pipeline complet.',
 'DTD Oxford VGG ; huit classes ; 960 références ; 944 uniques ; 315/315/314 ; dotted 104, autres 120 ; doublons SHA-256.',
 'Chargement OpenCV BGR ; affichage RGB ; gris ; quantification ; même image Train.',
 'Trois canaux vers une intensité uint8 ; Gray = 0.299R + 0.587G + 0.114B ; cvtColor BGR2GRAY.',
 '256 vers 16 ; Q = floor(Gray/16) ; gray // 16 ; 16×16 cases ; affichage fixe.',
 'Couples de pixels ; distance et direction ; exemple synthétique 4×4 ; GLCM16×16.',
 'Référence i ; voisin j ; C[i,j]+=1 ; 12 paires valides ; C(0,1)=2 ; bloc actif.',
 'Angles 0/45/90/135 ; distances1/2/3 ; ligne vers bas ; arrondis ; diagonales d1/d2 identiques.',
 'C orientée ; S=C+C^T ; P=S/sum(S) ; 12→24→1 ; comptes diagonaux doublés.',
 'ASM, contraste, corrélation, variance marginale lignes, IDM, entropie base2 ; conventions numériques.',
 '6×3×4=72 ; tenseur3×4×6 ; ravel C ; ordre distance-angle-descripteur ; noms stables.',
 'Train315 ; Validation315 ; Test314 ; SVM RBF StandardScaler ; RF ; C100 gamma.01 ; métriques macro ; aucun refit Train+Validation.',
 'Référence huit classes ; Test53,50% ; F1macro52,91% ; 168/314 ; matrice historique ; confusions mesurées.',
 'Quatre classes knitted/cracked/striped/fibrous ; 160/160 ; SVM62,50% ; F1macro62,86% ;100/160 ; tâches non comparables ; seuil70 non atteint ; Validation secondaire.',
 'Huit pages ; deux captures réelles ; réutilisation package ; inférence historique disponible sous conditions ; pas entraînement.',
 'Couleur ; quantification ; effectifs ; similarités ; orientation/échelle ; statistiques globales ; redondance ; perspectives non évaluées.'
]


def esc(value): return html.escape(str(value), quote=True)


def write_plan():
    colors=[('Background',WHITE),('Secondary background',LIGHT),('Primary',NAVY),
            ('Accent',BLUE),('Secondary accent',TEAL),('Body text',INK),('Secondary text',GRAY),('Divider',LINE)]
    spec='<!-- ppt-master-schema: design-spec/v1 -->\n# GLCM ENSAM - Design Spec\n\n## I. Project Information\n\n| Item | Value |\n| --- | --- |\n'
    info={'Project Name':'GLCM ENSAM','Canvas Format':'PPT 16:9, 1280 × 720','Page Count':'18',
     'Primary Language':'fr-FR','Target Audience':'Pr. Hammouch et étudiants ingénieurs ENSAM Rabat',
     'Communication Intent':'Expliquer prioritairement le mécanisme GLCM puis rendre compte des résultats et limites.',
     'Desired Audience Outcome':'Savoir suivre le comptage des paires et la construction des 72 caractéristiques.',
     'Core Message / Ask / Action':'Les relations entre intensités produisent une description interprétable, de portée limitée.',
     'Delivery Context':'Soutenance orale de 10–15 minutes, cible environ 14 minutes.',
     'Artifact Afterlife':'PPTX éditable, PDF et sources pour relecture.','Reading Mode':'presentation',
     'Content Strategy':'Ordre des 18 diapositives imposé ; notes pour détails et nuances.',
     'Design Style':'Éditorial scientifique sobre bleu/blanc/gris ; matrices et images comme preuves.',
     'AI Image Acquisition Path':'not applicable','Generation Mode':'continuous','Spec Refinement':'disabled',
     'Speaker Notes':'enabled — demande utilisateur et workflow par défaut',
     'Custom Animations':'disabled — aucune animation utile demandée','Narration Audio':'disabled — non demandée',
     'Created Date':'2026-12-02'}
    spec+=''.join(f'| {k} | {v} |\n' for k,v in info.items())
    spec+='\n## II. Canvas Specification\n\n| Property | Value |\n| --- | --- |\n| Format | PPT 16:9 |\n| Dimensions | 1280 × 720 |\n| viewBox | `0 0 1280 720` |\n| Margins | 56 px |\n| Content Area | 1168 × 570 |\n'
    spec+='\n## III. Visual Theme\n\n### Theme Style\n\n- **Mode**: custom\n- **Mode Behavior**: Progression pédagogique imposée : voir, compter, décrire, classifier, discuter.\n- **Visual style**: custom\n- **Visual Style Behavior**: Éditorial technique sobre, images authentiques et schémas de cellules ; aucune décoration superflue.\n- **Theme**: Relations de voisinage et matrices.\n- **Tone**: Scientifique et pédagogique.\n\n### Color Scheme\n\n| Role | HEX | Purpose |\n| --- | --- | --- |\n'
    spec+=''.join(f'| {role} | {color} | {role} |\n' for role,color in colors)
    spec+='\n## IV. Typography System\n\n### Font Plan\n\n| Role | Character (Reference) | Primary | English if non-English | Fallback tail |\n| --- | --- | --- | --- | --- |\n| Title | Sans serif lisible | Arial | Arial | sans-serif |\n| Body | Sans serif | Arial | Arial | sans-serif |\n| Code | Monospace | Consolas | Consolas | monospace |\n\n- **Title stack**: Arial\n- **Body stack**: Arial\n- **Code stack**: Consolas\n\n### Font Size Hierarchy\n\n| Purpose | Anchor Size (px) |\n| --- | ---: |\n| Body | 28 |\n| Title | 40 |\n| Subtitle | 28 |\n| Annotation | 20 |\n| Code | 23 |\n| Footer | 15 |\n| Data | 22 |\n| Display | 64 |\n'
    spec+='\n## V. Layout Principles\n\n### Deck-wide Direction\n\n- **Hierarchy direction**: Message, preuve visuelle, interprétation.\n- **Composition tendency**: Alterner comparaisons, schémas, matrices et résultats.\n- **Cross-page continuity**: Même exemple de voisinage et mêmes conventions.\n- **Spacing posture**: Aéré ; détails dans les notes.\n- **Spacing anchors**: 56, 24, 40, 0, 36 px.\n\n## VI. Icon Usage Specification\n\n- **Primary bundled library**: none\n\n| Icon Path | Suitable Scenarios |\n| --- | --- |\n\n## VIII. Image Resource List\n\n| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n'
    for a in DATA['assets']:
        w,h=a['dimensions']
        spec+=f"| {a['file']} | {w} × {h} | {w/h:.4f} | Preuve du projet | Image | Comparaison proportionnelle lisible | no-crop | user | Existing | {a['source']} | none | evidence |\n"
    spec+='\n## IX. Content Outline\n\n### Part 1: Présentation ENSAM — ordre imposé\n'
    for i,(title,message,content) in enumerate(zip(TITLES,MESSAGES,CONTENT),1):
        spec+=f'\n#### Slide {i:02d} - {title}\n\n- **Audience move**: Comprendre l’étape {i} et son rôle dans le pipeline.\n- **Relationships**: '+('order des étapes du pipeline.' if i in [3,5,9,11,13,14] else 'contrast des représentations et résultats ; membership des notions présentées.')+f'\n- **Title**: {title}\n- **Core message**: {message}\n- **Content**: {content}\n'
        if i==4:spec+='- **Visualization**: distribution-classes : effectifs par catégorie, barres horizontales.\n- **Native-ready**: distribution-classes=yes\n'
        if i in [8,9,11]:spec+='- **Visualization**: Grilles spatiales et matrices numériques pédagogiques ; objets mathématiques, pas un tableau de données métier.\n'
        if i in [15,16]:spec+='- **Visualization**: Heatmap de confusion historique ; représentation matricielle non disponible en chart natif ; formes éditables.\n- **Native-ready**: confusion=no\n'
    spec+='\n## X. Speaker Notes Requirements\n\n- **Generation**: enabled\n- **Filename**: match each SVG filename under `notes/`\n- **Content**: Expliquer le mécanisme et les limites, sans inventer de résultat ; sources du dépôt uniquement.\n- **Total duration**: Environ 14 minutes, à ajuster en répétition.\n- **Notes style**: Français oral académique.\n- **Presentation purpose**: Comprendre la GLCM et discuter honnêtement les résultats.\n'
    spec=spec.replace('| Display | 64 |','| Display | 64 |\n| Lead | 32 |')
    (ROOT/'design_spec.md').write_text(spec,encoding='utf-8')
    lock='<!-- ppt-master-schema: spec-lock/v1 -->\n# Execution Lock\n\n## canvas\n- viewBox: 0 0 1280 720\n- format: PPT 16:9\n\n## communication\n- primary_language: fr-FR\n- audience: Pr. Hammouch et étudiants ingénieurs ENSAM Rabat\n- objective: Expliquer les GLCM puis les résultats et limites.\n- core_message: Une représentation interprétable des relations entre intensités.\n- consumption_mode: presentation\n\n## mode\n- mode: custom\n- mode_behavior: Suivre les 18 pages imposées du mécanisme aux résultats.\n\n## visual_style\n- visual_style: custom\n- visual_style_behavior: Éditorial scientifique sobre bleu/blanc/gris, cellules et matrices comme langage visuel.\n\n## colors\n'
    for k,c in [('background',WHITE),('secondary_bg',LIGHT),('primary',NAVY),('accent',BLUE),('text',INK),('secondary_text',GRAY),('divider',LINE)]:lock+=f'- {k}: {c}\n'
    lock+='\n## typography\n- font_family: Arial\n- title_family: Arial\n- body_family: Arial\n- code_family: Consolas\n- body: 28\n- title: 40\n- subtitle: 28\n- annotation: 20\n- code: 23\n- footer: 15\n- data: 22\n- display: 64\n\n## icons\n- library: none\n- inventory: none\n\n## page_rhythm\n'
    for i in range(1,19):lock+=f'- P{i:02d}: '+('dense' if i in [9,12,15,16] else 'breathing' if i in [1,3,13,18] else 'anchor')+'\n'
    lock+='\n## pptx_structure\n- mode: flat\n\n## images\n'
    for i,a in enumerate(DATA['assets']):lock+=f"- asset{i+1}: images/{a['file']} | source=user | crop=no-crop\n"
    lock+='\n## forbidden\n- `mask`, `<style>`, `class`, external CSS, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`, `<set>`, `<script>` / event attributes, `<iframe>`\n- HTML named entities in text; write typography as raw Unicode and escape XML reserved characters\n- Do not invent experiments, metrics or screenshots. (user)\n'
    lock=lock.replace('- display: 64','- display: 64\n- lead: 32')
    (ROOT/'spec_lock.md').write_text(lock,encoding='utf-8')
    (ROOT/'architecture_editoriale.md').write_text('''# Architecture éditoriale validée par le brief utilisateur

Le plan exact de 18 diapositives est conservé. L’utilisateur a délégué la création
complète : les choix ci-dessous sont des décisions de production, pas des reçus
de confirmation simulés.

Trois directions ont été considérées : carnet de calcul à grilles (chaque étape
proche d’un exemple chiffré), reportage visuel DTD (photographies dominantes),
exposé éditorial technique (alternance de comparaison, comptage et preuves).
La troisième est retenue : elle réserve la plus grande place aux explications
5–13 tout en conservant les images et les résultats. Aucun template générique
ni image externe ou générée par IA n’est nécessaire. Design libre, 1280×720.

1–4 : contexte et données ; 5–13 : contribution technique ; 14–16 : protocole
et résultats ; 17–18 : démonstration et recul scientifique. Aucune annexe
supplémentaire n’est ajoutée pour respecter les 18 pages. Les détails de phase 07
restent dans les notes et la discussion de redondance ; ils ne remplacent pas
le résultat principal à huit classes. Aucune nouvelle expérience exécutée.

Les deux ensembles de durées du brief dépassent 15 minutes à leur borne haute.
La cible opérationnelle est environ 14 minutes, avec notes concises et priorité
aux pages 5–13. Une répétition orale reste nécessaire.
''',encoding='utf-8')


class Slide:
    def __init__(self,n,dark=False):
        self.n=n;self.dark=dark;self.parts=[]
        self.rect(0,0,1280,720,NAVY if dark else WHITE)
        if n!=1:
            self.text(56,50,('01 / MÉTHODE' if n<=13 else '02 / EXPÉRIMENTATION' if n<=16 else '03 / SYNTHÈSE'),16,GRAY if not dark else '#B9CDE0')
            self.text(56,103,TITLES[n-1],40,WHITE if dark else NAVY,True)
            self.text(56,148,MESSAGES[n-1],24,GRAY if not dark else '#C6D7E7')
        self.text(56,694,'ENSAM Rabat · INDIA · GLCM',15,GRAY if not dark else '#BDD0E1')
        self.text(1224,694,f'{n:02d} / 18',15,GRAY if not dark else '#BDD0E1',anchor='end')
    def rect(self,x,y,w,h,fill,stroke=None,sw=1):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw}"' if stroke else '')+'/>')
    def text(self,x,y,s,size=28,color=INK,bold=False,anchor='start',font='Arial',rotate=None):
        attrs=f' x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}"'
        if bold:attrs+=' font-weight="bold"'
        if font!='Arial':attrs+=f' font-family="{font}"'
        if font=='Consolas':attrs+=' xml:space="preserve"'
        if rotate is not None:attrs+=f' transform="rotate({rotate} {x} {y})"'
        lines=str(s).split('\n')
        inside=esc(lines[0])+''.join(f'<tspan x="{x}" dy="{round(size*1.3,1)}">{esc(l)}</tspan>' for l in lines[1:])
        self.parts.append('<text'+attrs+'>'+inside+'</text>')
    def line(self,x1,y1,x2,y2,color=LINE,width=2,arrow=False):
        self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"'+(' marker-end="url(#arrow)"' if arrow else '')+'/>')
    def picture(self,name,x,y,w,h):
        self.parts.append(f'<image href="../images/{name}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"/>')
    def source(self,t):self.text(56,659,t,15,GRAY if not self.dark else '#BDD0E1')
    def callout(self,t,y=610):
        self.rect(56,y-29,1168,46,LIGHT)
        self.text(76,y+2,t,23,NAVY)
    def code(self,x,y,w,lines,size=23):
        self.rect(x,y,w,len(lines)*(size*1.4)+32,NAVY)
        self.text(x+20,y+29,'\n'.join(lines),size,'#F3F6FA',font='Consolas')
    def formula(self,key,latex,preview,x,y,w,h,size=28):
        meta=json.dumps({'latex':latex,'display':'block','font_size':size,'color':NAVY,'align':'left'})
        self.parts.append(f'<g id="{key}" data-pptx-replace-with="formula" data-pptx-x="{x}" data-pptx-y="{y}" data-pptx-width="{w}" data-pptx-height="{h}" data-pptx-bounds="{x} {y} {w} {h}"><metadata type="application/json">{esc(meta)}</metadata>')
        self.text(x,y+h*0.6,preview,size,NAVY,font='Cambria Math')
        self.parts.append('</g>')
    def grid(self,m,x,y,cell=58,heat=False,labels=False,fractions=False,size=24):
        mx=max(float(v) for row in m for v in row) or 1
        for i,row in enumerate(m):
            for j,v in enumerate(row):
                a=float(v)/mx
                if heat:
                    c='#' + ''.join(f'{round(241*(1-a)+q*a):02X}' for q in [36,93,179])
                else:c=['#EEF1F4','#CCD5DF','#7A91A9','#263E55'][int(v)%4]
                self.rect(x+j*cell,y+i*cell,cell,cell,c,WHITE,2)
                value=(f'{int(round(v*24))}/24' if v else '0') if fractions else str(v)
                self.text(x+(j+.5)*cell,y+(i+.62)*cell,value,size,WHITE if (heat and a>.62) or (not heat and int(v)%4>=2) else INK,anchor='middle')
        if labels:
            for k in range(len(m)):
                self.text(x+(k+.5)*cell,y-12,k,19,GRAY,anchor='middle')
                self.text(x-14,y+(k+.62)*cell,k,19,GRAY,anchor='end')
    def save(self):
        role='cover' if self.n==1 else 'ending' if self.n==18 else 'content'
        head=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720" font-family="Arial" data-pptx-page-role="{role}">'
        defs='<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="'+BLUE+'"/></marker></defs>'
        (ROOT/'svg_output'/f'{self.n:02d}_diapositive.svg').write_text(head+defs+''.join(self.parts)+'</svg>',encoding='utf-8')


def make(n):
    s=Slide(n,n in [1,18]); q=DATA['example']['quantifie']; c=[r[:4] for r in DATA['example']['orientee_d1_a0'][:4]]
    sym=[r[:4] for r in DATA['example']['symetrique_d1_a0'][:4]]
    p=[r[:4] for r in DATA['example']['normalisee_d1_a0'][:4]]
    if n==1:
        s.rect(930,0,350,720,'#E8EEF5')
        s.rect(56,46,166,78,WHITE);s.picture('ensam.png',65,51,148,68)
        s.text(56,176,'MINI-PROJET · TRAITEMENT D’IMAGES',18,'#C5D7E7',True)
        s.text(56,251,'Classification',54,WHITE,True)
        s.text(56,316,'d’images numériques',54,WHITE,True)
        s.text(56,381,'par matrices de cooccurrence',39,WHITE)
        s.text(56,454,'GLCM',66,'#8FB8F0',True)
        s.text(56,525,'Saad Sahraoui  ·  Hassna Aitiaz',27,WHITE,True)
        s.text(56,568,'Encadrant : Pr. Hammouch',25,'#D1E0EC')
        s.text(56,613,'ENSAM Rabat · Filière INDIA · 2026–2027',22,'#D1E0EC')
        s.text(56,645,'Présentation : jeudi 3 décembre 2026',20,'#D1E0EC')
        s.grid(q,960,220,64)
        s.text(1088,527,'Des pixels',25,NAVY,True,anchor='middle')
        s.text(1088,564,'aux textures',25,NAVY,True,anchor='middle')
        s.text(1088,610,'Exemple synthétique',16,GRAY,anchor='middle')
    elif n==2:
        for i,label in enumerate(['banded','chequered','knitted','cracked']):
            x=56+i*296;s.picture(f'texture_train_{label}.png',x,206,270,235)
            s.text(x+135,477,label,27,NAVY,True,anchor='middle')
        s.text(56,536,'Texture : répétition et organisation de motifs dans une image.',28,INK)
        s.text(56,579,'Objectif : reconnaître ces motifs à partir de relations entre pixels.',27,BLUE,True)
        s.source('Exemples DTD, partition Train uniquement · usages : reconnaissance visuelle et inspection de matériaux.')
    elif n==3:
        words=['Image','Prétraitement','GLCM','Caractéristiques','Classification','Résultats']
        for i,w in enumerate(words):
            x=56+i*198;s.rect(x,243,176,118,LIGHT if i%2==0 else '#F4F7FA')
            s.text(x+88,279,f'0{i+1}',20,BLUE,True,anchor='middle')
            s.text(x+88,321,w,23,NAVY,True,anchor='middle')
            if i<5:s.line(x+178,301,x+195,301,BLUE,2,True)
        for y,num,a,b in [(439,'01','Comprendre','Matrices et relations spatiales'),(515,'02','Construire','Six descripteurs, deux classifieurs'),(591,'03','Démontrer','Interface Streamlit et résultats traçables')]:
            s.text(56,y,num,27,BLUE,True);s.text(117,y,a,28,NAVY,True);s.text(400,y,b,28,GRAY)
        s.source('Démarche du projet : principes → implémentation → expérimentation → démonstration.')
    elif n==4:
        s.text(56,209,'Describable Textures Dataset',27,NAVY,True)
        s.text(56,244,'Oxford VGG · sous-ensemble expérimental',23,GRAY)
        s.parts.append('<g id="distribution-classes" data-pptx-replace-with="chart" data-pptx-bounds="56 272 710 335">')
        vals=[DATA['class_counts'][c] for c in DATA['classes']]
        meta={'name':'distribution-classes','type':'bar','x':56,'y':272,'width':710,'height':335,
            'categories':DATA['classes'],'series':[{'name':'Images uniques','values':vals}],
            'show_legend':False,'data_labels':{'show_value':True,'position':'outside_end','number_format':'0','font_size':20},
            'axes':{'value':{'minimum':0,'maximum':120,'major_unit':40}},
            'style':{'colors':[BLUE]}}
        s.parts.append('<metadata type="application/json">'+esc(json.dumps(meta))+'</metadata>')
        s.parts.append('<!-- chart-plot-area: object=distribution-classes | 216,280,696,607 -->')
        for i,(cl,v) in enumerate(zip(DATA['classes'],vals)):
            y=280+39*i;s.text(56,y+23,cl,23,INK);s.rect(216,y,4*v,27,BLUE)
            s.text(216+4*v+12,y+23,v,23,NAVY,True)
        s.parts.append('</g>')
        for y,v,label in [(282,'960','références initiales'),(389,'944','contenus uniques')]:
            s.text(835,y,v,64,BLUE,True);s.text(835,y+36,label,25,GRAY)
        s.text(835,493,'315  /  315  /  314',32,NAVY,True)
        s.text(835,531,'Train / Validation / Test',24,GRAY)
        s.text(835,589,'Zéro SHA-256 partagé',25,NAVY,True)
        s.source('Source : manifeste expérimental DTD propre · 16 références dupliquées exclues dans dotted.')
    elif n==5:
        for i,(f,label) in enumerate([('exemple_rgb.png','RGB pour l’affichage'),('exemple_gris.png','Gris : 0–255'),('exemple_quantifie.png','Quantifiée : 0–15')]):
            x=56+i*404;s.picture(f,x,218,360,290);s.text(x+180,547,label,25,NAVY,True,anchor='middle')
            if i<2:s.line(x+367,362,x+397,362,BLUE,2,True)
        s.callout('Chargement BGR → conversion adaptée → quantification déterministe.')
        s.source('Même image DTD Train (knitted) · aperçus dérivés · original et données de calcul préservés.')
    elif n==6:
        s.picture('exemple_rgb.png',56,222,278,270);s.picture('exemple_gris.png',367,222,278,270)
        s.text(195,532,'RGB · 3 canaux',24,NAVY,True,anchor='middle');s.text(506,532,'Gris · 1 canal',24,NAVY,True,anchor='middle')
        s.text(697,233,'Gray = 0,299R',28,NAVY,True);s.text(697,275,'+ 0,587G + 0,114B',28,NAVY,True)
        s.code(685,323,539,['bgr = load_image(path)','gray = cv2.cvtColor(','    bgr, cv2.COLOR_BGR2GRAY',')'],22)
        s.text(697,532,'uint8 · valeurs entières 0–255',23,GRAY)
        s.callout('L’ordre BGR/RGB est explicite ; la conversion supprime l’information couleur.')
        s.source('Source : glcm_texture/preprocessing.py · formule pondérée avec arrondis de cvtColor.')
    elif n==7:
        s.picture('exemple_gris.png',56,216,290,276);s.picture('exemple_quantifie.png',380,216,290,276)
        s.text(201,529,'256 niveaux possibles',23,NAVY,True,anchor='middle');s.text(525,529,'16 indices : 0–15',23,NAVY,True,anchor='middle')
        s.formula('quantification',r'Q(x,y)=\left\lfloor\frac{Gray(x,y)}{16}\right\rfloor','Q(x,y) = ⌊Gray(x,y) / 16⌋',720,205,490,92,30)
        s.code(720,335,504,['q = gray // 16'],26)
        s.text(720,461,'256 × 256 → 16 × 16',32,BLUE,True)
        s.text(720,509,'Moins de cases à estimer',26,GRAY)
        for i in range(16):s.rect(56+i*38,563,38,25,'#'+f'{i*17:02X}'*3)
        s.text(56,613,'0',20,GRAY);s.text(664,613,'15',20,GRAY,anchor='end')
        s.source('Source : quantize_grayscale · échelle d’affichage fixe, distincte des indices de calcul.')
    elif n==8:
        s.grid(q,86,238,78)
        s.line(209,276,257,276,BLUE,4,True)
        s.text(86,207,'Image quantifiée Q',27,NAVY,True)
        s.text(86,597,'Exemple synthétique 4 × 4',22,GRAY)
        s.text(537,237,'Un pixel de référence : i',29,NAVY,True)
        s.text(537,298,'Un voisin : j',29,NAVY,True)
        s.text(537,369,'Pour d = 1 et θ = 0° :',27,GRAY)
        s.text(537,419,'voisin immédiatement à droite',28,BLUE,True)
        s.text(537,499,'C(i,j) = nombre de couples (i,j)',29,NAVY)
        s.text(537,556,'16 niveaux → matrice 16 × 16',30,NAVY,True)
        s.source('Exemple déterministe : docs/audit_final/exemple_4x4.json · aucune image DTD utilisée pour cette grille.')
    elif n==9:
        s.grid(q,66,241,57);s.line(181,269,209,269,BLUE,3,True)
        s.text(66,211,'Q : niveaux observés 0–3',23,NAVY,True)
        s.text(66,521,'4 lignes × 3 paires',26,GRAY)
        s.text(66,561,'12 couples valides',28,BLUE,True)
        s.grid(c,371,241,57,True,True)
        s.text(371,211,'C orientée',25,NAVY,True)
        s.text(371,521,'C(0,1) = 2',28,BLUE,True)
        s.text(371,561,'Ligne : i · colonne : j',22,GRAY)
        s.code(681,220,543,['C = np.zeros((16, 16), dtype=int)','for r in range(q.shape[0]):','    for c in range(q.shape[1] - 1):','        i, j = q[r, c], q[r, c + 1]','        C[i, j] += 1'],21)
        s.text(695,462,'Comptage pédagogique',26,NAVY,True)
        s.text(695,507,'Aucun voisin hors de l’image.',24,GRAY)
        s.callout('Bloc actif 0–3 affiché ; les autres cases de la GLCM 16 × 16 sont nulles.')
        s.source('Code pédagogique équivalent au comptage orienté horizontal, d=1 · pas de symétrisation ici.')
    elif n==10:
        cx,cy=332,337
        for i in range(5):
            for j in range(5):s.rect(167+j*66,205+i*66,64,64,LIGHT)
        s.rect(299,337,64,64,BLUE)
        for dx,dy,a in [(1,0,'0°'),(1,1,'45°'),(0,1,'90°'),(-1,1,'135°')]:
            s.line(cx,cy+32,cx+dx*130,cy+32+dy*130,BLUE,3,True)
            s.text(cx+dx*170,cy+32+dy*155,a,27,NAVY,True,anchor='middle')
        s.text(160,200,'Coordonnées image : lignes vers le bas',21,GRAY)
        s.text(718,238,'Distances : 1, 2 et 3 pixels',31,NAVY,True)
        s.text(718,300,'Δligne = arrondi(d sin θ)',26,GRAY)
        s.text(718,344,'Δcolonne = arrondi(d cos θ)',26,GRAY)
        s.text(718,427,'Attention aux arrondis',29,BLUE,True)
        s.text(718,479,'d=1 et d=2 en diagonale :',25,NAVY)
        s.text(718,520,'même offset (1, ±1)',28,NAVY,True)
        s.callout('Ces paramètres observent des voisinages distincts, sauf les diagonales d1/d2.')
        s.source('Source : scikit-image graycomatrix, conventions du projet · redondance vérifiée en phase 07.')
    elif n==11:
        for x,m,title,subtitle,frac in [(86,c,'C · orientée','Σ C = 12',False),(483,sym,'S · symétrique','Σ S = 24',False),(880,p,'P · normalisée','Σ P = 1',True)]:
            s.text(x,207,title,29,NAVY,True);s.grid(m,x,330,55,True,True,frac,23 if not frac else 19)
            s.text(x+110,580,subtitle,29,BLUE,True,anchor='middle')
        s.text(86,246,'d=1 ; θ=0°',23,GRAY)
        s.formula('symetrie',r'S=C+C^T','S = C + Cᵀ',483,217,268,53,28)
        s.formula('normalisation',r'P(i,j)=\frac{S(i,j)}{\sum\nolimits_{a,b}S(a,b)}','P(i,j) = S(i,j) / ΣS',880,221,330,83,23)
        s.callout('Les comptes diagonaux sont aussi doublés : C(2,2)=2 → S(2,2)=4 → P=4/24.',620)
        s.source('Exemple synthétique ; bloc actif 0–3 ; toutes les autres cases sont nulles · symmetric=True, normed=True.')
    elif n==12:
        descriptors=[('ASM',r'\sum_{i,j}P(i,j)^2','Σ P(i,j)²','Concentration des cooccurrences'),
            ('Contraste',r'\sum_{i,j}(i-j)^2P(i,j)','Σ (i−j)² P(i,j)','Écarts d’intensité entre voisins'),
            ('Corrélation',r'\frac{\sum_{i,j}(i-\mu_x)(j-\mu_y)P(i,j)}{\sigma_x\sigma_y}','Σ (i−μx)(j−μy)P / (σxσy)','Dépendance entre niveaux voisins'),
            ('Variance',r'\sum_{i,j}(i-\mu_x)^2P(i,j)','Σ (i−μx)² P(i,j)','Dispersion marginale des lignes'),
            ('IDM',r'\sum_{i,j}\frac{P(i,j)}{1+(i-j)^2}','Σ P(i,j) / (1+(i−j)²)','Homogénéité des intensités'),
            ('Entropie',r'-\sum_{P(i,j)>0}P(i,j)\log_2P(i,j)','−Σ P(i,j) log₂ P(i,j)','Dispersion des probabilités, en bits')]
        for k,(label,latex,preview,meaning) in enumerate(descriptors):
            x=56+(k%2)*610;y=184+(k//2)*142
            s.line(x,y+138,x+558,y+138,LINE)
            s.text(x,y+27,label,28,BLUE,True)
            s.formula('descripteur-'+str(k),latex.replace(r'\sum',r'\sum\nolimits'),preview,x,y+36,558,78,24)
            s.text(x,y+128,meaning,22,GRAY)
        s.text(56,640,'P normalisée · μx, μy : moyennes marginales · σx, σy : écarts-types marginaux',19,GRAY)
        s.source('Source : features.py · ASM ≠ Energy · corrélation = 0 si marge constante · entropie : ignorer P=0.')
    elif n==13:
        s.text(56,253,'6',80,BLUE,True);s.text(195,253,'× 3 × 4',64,NAVY,True)
        s.text(56,303,'descripteurs × distances × directions',26,GRAY)
        s.text(791,270,'72',116,BLUE,True);s.text(1000,260,'valeurs',34,NAVY,True)
        for d in range(3):
            for a in range(4):
                for f in range(6):s.rect(56+(a*6+f)*24,370+d*37,21,28,[NAVY,BLUE,TEAL][d])
            s.text(654,393+d*37,f'd={d+1}',22,GRAY)
        s.text(56,514,'Tenseur (3, 4, 6) → vecteur (72,)',30,NAVY,True)
        s.code(742,357,482,['tensor = extract_glcm_features(G)','vector = tensor.ravel(order="C")'],22)
        s.text(742,492,'Ordre : distance → angle → descripteur',22,GRAY)
        s.callout('asm_d1_a0 … entropy_d3_a135 · ordre identique pour toutes les images.')
        s.source('Source : FEATURE_COLUMNS et flatten_glcm_features · 12 GLCM · aucune moyenne ni métadonnée en entrée ML.')
    elif n==14:
        for i,(label,v,desc) in enumerate([('TRAIN','315','Ajuster scaler + modèle'),('VALIDATION','315','Comparer et sélectionner'),('TEST HISTORIQUE','314','Une seule évaluation finale')]):
            x=56+404*i;s.text(x,226,label,22,GRAY,True);s.text(x,302,v,64,BLUE,True);s.text(x,351,desc,25,NAVY,True)
        s.line(56,395,1224,395,LINE)
        s.text(56,452,'SVM RBF',30,NAVY,True);s.text(56,499,'StandardScaler → SVC',27,BLUE,True)
        s.text(56,541,'C=100 · gamma=0,01',24,GRAY)
        s.text(699,452,'Random Forest',30,NAVY,True);s.text(699,499,'Sans standardisation obligatoire',26,GRAY)
        s.callout('Accuracy · précision macro · rappel macro · F1 macro · balanced accuracy')
        s.source('Phase 06 : hyperparamètres choisis sur Validation ; fit Train uniquement · aucun nouvel accès Test.')
    elif n in [15,16]:
        data=DATA['test8'] if n==15 else DATA['validation4'];m=data['confusion_matrix'];classes=data['classes']
        cell=46 if n==15 else 75;x=217 if n==15 else 170;y=258
        s.grid(m,x,y,cell,True,size=21 if n==15 else 28)
        for k,cl in enumerate(classes):
            s.text(x-14,y+(k+.62)*cell,cl,20 if n==15 else 23,INK,anchor='end')
            s.text(x+(k+.5)*cell,y-18,cl,18 if n==15 else 22,INK,rotate=-40)
        if n==15:s.text(790,602,'Lignes : réel · colonnes : prédit',21,GRAY)
        else:s.text(170,581,'Lignes réelles · colonnes prédites',19,GRAY)
        if n==15:
            s.text(790,245,'53,50 %',70,BLUE,True);s.text(790,287,'Accuracy · Test historique',25,GRAY)
            s.text(790,373,'52,91 %',57,NAVY,True);s.text(790,410,'F1 macro',25,GRAY)
            s.text(790,491,'168 / 314 correctes',31,NAVY,True)
            s.text(790,551,'Référence principale du projet',24,BLUE,True)
            s.source('Rapport historique phase 06 · lignes = classes réelles · comptes conservés · aucune métrique recalculée.')
        else:
            s.text(734,224,'62,50 %',62,BLUE,True);s.text(734,260,'Accuracy · Validation',25,GRAY)
            s.text(734,323,'F1 macro : 62,86 %',31,NAVY,True)
            s.text(734,373,'100 / 160 correctes',29,NAVY,True)
            s.text(734,424,'160 Train · 160 Validation',25,GRAY)
            s.text(734,466,'8 classes : 53,50 % sur Test',24,GRAY)
            s.text(734,503,'Périmètres et partitions différents.',23,BLUE,True)
            s.text(734,551,'Objectif exploratoire 70 % non atteint.',23,NAVY,True)
            s.callout('Validation réutilisée : contrôle de développement, pas un test indépendant.',620)
            s.source('Phase 08 · classes sélectionnées sur Train uniquement · 72 features · comparaison directe interdite.')
    elif n==17:
        s.picture('streamlit_dashboard.png',56,196,754,403)
        s.text(837,240,'8 pages',42,BLUE,True)
        s.text(837,303,'Dashboard · Dataset',24,NAVY)
        s.text(837,351,'Prétraitement · GLCM',24,NAVY)
        s.text(837,399,'Caractéristiques',24,NAVY)
        s.text(837,437,'Classification',24,NAVY)
        s.text(837,485,'Résultats · Limites',24,NAVY)
        s.text(837,563,'Démonstration qualitative',23,BLUE,True)
        s.source('Capture réelle phase 09 · inférence SVM historique selon artefacts disponibles · aucun entraînement automatique.')
    elif n==18:
        s.text(56,223,'CE QUI EST ÉTABLI',20,'#A7C6E7',True)
        s.text(56,275,'Pipeline complet et interprétable',32,WHITE,True)
        s.text(56,322,'Résultats traçables et reproductibles',29,'#D8E5F0')
        s.text(56,369,'Redondance diagonale vérifiée',28,'#D8E5F0')
        s.text(56,427,'LIMITES À INTERPRÉTER AVEC PRUDENCE',20,'#A7C6E7',True)
        s.text(56,472,'Couleur perdue · quantification à 16 niveaux',26,WHITE)
        s.text(56,512,'Peu de Train · motifs proches et variables',26,WHITE)
        s.text(56,552,'Orientation / échelle · statistiques globales',26,WHITE)
        s.line(786,207,786,610,'#57748D')
        s.text(834,226,'PERSPECTIVES',22,'#A7C6E7',True)
        s.text(834,288,'Plus de données',29,WHITE)
        s.text(834,344,'Descripteurs couleur',29,WHITE)
        s.text(834,400,'Méthodes locales plus riches',26,WHITE)
        s.text(834,456,'Deep learning : travaux futurs',25,WHITE)
        s.text(834,530,'Pistes non expérimentées',23,'#A7C6E7')
        s.text(56,617,'Performance modérée ; aucune cause d’erreur isolée par ablation.',25,'#BCD1E4')
        s.source('Phase 07 : 72 → 60, meilleure moyenne CV sans gain Validation · aucune perspective présentée comme un résultat.')
    s.save()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--plan',action='store_true')
    parser.add_argument('--start',type=int,default=1)
    parser.add_argument('--end',type=int,default=18)
    parser.add_argument('--notes',action='store_true')
    args=parser.parse_args()
    if args.plan:write_plan();return
    if args.notes:
        (ROOT/'notes/total.md').write_text('\n\n---\n\n'.join(f'# {i:02d}_diapositive\n\n{note}' for i,note in enumerate(NOTES,1)),encoding='utf-8');return
    for n in range(args.start,args.end+1):make(n)
    print(f'Diapositives {args.start}–{args.end} écrites, sans apprentissage ni prédiction.')


if __name__=='__main__':main()
