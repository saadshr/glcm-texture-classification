"""Préparer uniquement les sources de la présentation, sans apprentissage ML."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import shutil
import sys

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
from glcm_texture.preprocessing import load_image, to_grayscale, quantize_grayscale
from glcm_texture.features import FEATURE_COLUMNS


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    images = HERE / 'images'
    images.mkdir(exist_ok=True)
    records = []
    rows = list(csv.DictReader((REPO / 'data/metadata/dtd_split1_clean_manifest.csv').open(encoding='utf-8')))
    assert len(rows) == 944
    counts = Counter(r['experimental_split'] for r in rows)
    assert dict(counts) == {'train': 315, 'validation': 315, 'test': 314}
    # Filtrer les métadonnées avant tout accès à un fichier image.
    train = [r for r in rows if r['experimental_split'] == 'train']
    classes = ['banded','chequered','dotted','fibrous','knitted','woven','cracked','striped']
    for label in ['banded', 'chequered', 'knitted', 'cracked']:
        # Exemple de tricot sans motif de marque, choisi pour l'illustration seule.
        row = next(r for r in train if r['class_label'] == label and
                   (label != 'knitted' or r['relative_image_path'].endswith('knitted_0085.jpg')))
        source = REPO / row['relative_image_path']
        assert row['experimental_split'] == 'train'
        assert digest(source) == row['sha256']
        bgr = load_image(source)
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        output = images / f'texture_train_{label}.png'
        # Aperçu dérivé seulement : l'image officielle n'est jamais écrite.
        preview = Image.fromarray(rgb)
        preview.thumbnail((640, 640), Image.Resampling.LANCZOS)
        preview.save(output, dpi=(300,300))
        records.append({'file': output.name, 'source': row['relative_image_path'],
                        'partition': 'train', 'source_sha256': row['sha256'],
                        'method': 'Aperçu dérivé proportionnel, image source intacte.'})
        if label == 'knitted':
            gray = to_grayscale(bgr, color_order='BGR')
            q = quantize_grayscale(gray)
            for filename, array in [('exemple_rgb.png',rgb),('exemple_gris.png',gray),
                                    ('exemple_quantifie.png',(q.astype(np.uint16)*17).astype(np.uint8))]:
                im = Image.fromarray(array)
                im.thumbnail((900,900), Image.Resampling.NEAREST)
                im.save(images/filename, dpi=(300,300))
                records.append({'file':filename,'source':row['relative_image_path'],
                    'partition':'train','source_sha256':row['sha256'],
                    'method':'Prétraitement existant ; aperçu seul. Q affiché sur 0–255, valeurs de calcul 0–15.'})
    for filename, relative in [
        ('ensam.png','rapport/logos/EnsamLogoSVGSansBg.png'),
        ('streamlit_dashboard.png','docs/screenshots/09_streamlit/01_dashboard.png')]:
        source=REPO/relative
        shutil.copy2(source,images/filename)
        records.append({'file':filename,'source':relative,'source_sha256':digest(source),
                        'method':'Copie de la ressource historique, sans modification.'})
    unused = images/'streamlit_glcm.png'
    if unused.exists():
        # Retirer uniquement notre copie temporaire, jamais la capture historique.
        assert digest(unused)==digest(REPO/'docs/screenshots/09_streamlit/11_glcm_normalized_matrix.png')
        unused.unlink()
    audit=REPO/'docs/audit_final/exemple_4x4.json'
    example=json.loads(audit.read_text(encoding='utf-8'))
    t6=json.loads((REPO/'docs/results/06_classification/test_final.json').read_text(encoding='utf-8'))
    v6=json.loads((REPO/'docs/results/06_classification/validation.json').read_text(encoding='utf-8'))
    v8=json.loads((REPO/'docs/results/08_four_class/validation.json').read_text(encoding='utf-8'))
    assert t6['samples']==314 and v8['samples']==160
    # Lecture des rapports déjà publiés uniquement ; ni métrique ni prédiction recalculée.
    evidence={'classes':classes,'class_counts':dict(Counter(r['class_label'] for r in rows)),
        'split_counts':dict(counts),'feature_columns':list(FEATURE_COLUMNS),
        'example':example,'test8':t6,'validation8_selected':v6['selected'],
        'validation8_best_by_model':v6['best_by_model'],'validation4':v8,
        'assets':records,'test_images_opened':0,'test_feature_rows_loaded':0,
        'training_calls':0,'prediction_calls':0,'historical_metrics_recomputed':False}
    for rec in records:
        with Image.open(images/rec['file']) as im:rec['dimensions']=list(im.size)
        rec['sha256']=digest(images/rec['file'])
    (HERE/'sources_verifiees.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'train_images_opened':4,'test_images_opened':0,'counts':dict(counts),
        'class_counts':evidence['class_counts'],'assets':len(records)},ensure_ascii=False))


if __name__ == '__main__':
    main()
