"""Contrôles de livraison documentaire ; aucun fit/predict ou accès image Test."""
from pathlib import Path
import ast
import csv
import hashlib
import json
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFont, ImageStat

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]


def main():
    checks=[]
    def verify(name,condition):
        if not condition:raise AssertionError(name)
        checks.append(name)
    evidence=json.loads((HERE/'sources_verifiees.json').read_text(encoding='utf-8'))
    verify('944 références expérimentales',sum(evidence['class_counts'].values())==944)
    verify('8 catégories',len(evidence['class_counts'])==8)
    verify('Partitions 315/315/314',evidence['split_counts']=={'train':315,'validation':315,'test':314})
    verify('72 noms uniques et ordre historique',len(evidence['feature_columns'])==len(set(evidence['feature_columns']))==72
        and evidence['feature_columns'][0]=='asm_d1_a0' and evidence['feature_columns'][-1]=='entropy_d3_a135')
    t=evidence['test8'];v=evidence['validation4']
    verify('Accuracy Test historique 53,50 %',f"{100*t['metrics']['accuracy']:.2f}"=='53.50')
    verify('F1 Test historique 52,91 %',f"{100*t['metrics']['f1_macro']:.2f}"=='52.91')
    verify('Accuracy Validation quatre classes 62,50 %',f"{100*v['metrics']['accuracy']:.2f}"=='62.50')
    verify('F1 Validation quatre classes 62,86 %',f"{100*v['metrics']['f1_macro']:.2f}"=='62.86')
    verify('Classes complémentaires exactes',v['classes']==['knitted','cracked','striped','fibrous'])
    verify('Matrices de confusion copiées, non recalculées',len(t['confusion_matrix'])==8 and len(v['confusion_matrix'])==4)
    official=json.loads((REPO/'docs/audit_final/exemple_4x4.json').read_text(encoding='utf-8'))
    verify('Exemple pédagogique historique préservé',evidence['example']==official)
    svg=ET.parse(HERE/'svg_output/04_diapositive.svg')
    chart=next(g for g in svg.getroot() if g.attrib.get('id')=='distribution-classes')
    bars=chart.findall('{http://www.w3.org/2000/svg}rect')
    values=[evidence['class_counts'][c] for c in evidence['classes']]
    verify('Géométrie des huit barres : origine zéro, quatre pixels par image',len(bars)==8 and
        all(float(b.attrib['x'])==216 and float(b.attrib['width'])==4*v for b,v in zip(bars,values)))
    clean=json.loads((REPO/'data/metadata/dtd_split1_clean_integrity.json').read_text(encoding='utf-8'))
    manifest=REPO/'data/metadata/dtd_split1_clean_manifest.csv'
    verify('Empreinte du manifeste expérimental inchangée',hashlib.sha256(manifest.read_bytes()).hexdigest()==clean['manifest_sha256'])
    for a in evidence['assets']:
        p=HERE/'images'/a['file']
        verify('Ressource lisible et empreinte : '+a['file'],p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256'])
        if a.get('partition'):
            verify('Exemple exclusivement Train : '+a['file'],a['partition']=='train')
            source=REPO/a['source']
            # Intégrité binaire seule, sans décoder de nouvelle image.
            verify('Original inchangé : '+a['file'],hashlib.sha256(source.read_bytes()).hexdigest()==a['source_sha256'])
    for filename in ['preparer_sources.py','construire_diaporama.py']:
        tree=ast.parse((HERE/filename).read_text(encoding='utf-8'))
        forbidden=[n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Attribute) and n.func.attr in ['fit','predict','predict_proba','decision_function']]
        verify('Aucun entraînement/prédiction dans '+filename,not forbidden)
    pptx=HERE/'presentation_glcm_ensam_finale.pptx'
    with ZipFile(pptx) as z:
        slide_names=sorted([n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)],key=lambda x:int(re.search(r'(\d+)\.xml',x).group(1)))
        note_names=[n for n in z.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',n)]
        verify('18 diapositives PowerPoint',len(slide_names)==18)
        verify('18 notes orales PowerPoint',len(note_names)==18)
        for n in z.namelist():
            if n.endswith(('.xml','.rels')):ET.fromstring(z.read(n))
        verify('Toutes les parties XML sont bien formées',True)
        text=' '.join(' '.join(ET.fromstring(z.read(n)).itertext()) for n in slide_names)
        for phrase in ['Saad Sahraoui','Hassna Aitiaz','Pr. Hammouch','53,50 %','52,91 %','62,50 %','62,86 %','100 / 160','168 / 314','non atteint','pas un test indépendant']:
            verify('Texte présent : '+phrase,phrase in text)
        verify('Pas de texte de remplissage',not re.search(r'lorem ipsum|\[insert|\bTODO\b',text,re.I))
        charts=[n for n in z.namelist() if re.fullmatch(r'ppt/charts/chart\d+\.xml',n)]
        verify('Graphique de distribution natif',len(charts)==1)
        verify('Classeur de données embarqué',any(n.startswith('ppt/embeddings/') and n.endswith('.xlsx') for n in z.namelist()))
        chart_root=ET.fromstring(z.read(charts[0]))
        cns='{http://schemas.openxmlformats.org/drawingml/2006/chart}'
        chart_values=[int(x.text) for x in chart_root.findall('.//'+cns+'val/'+cns+'numRef/'+cns+'numCache/'+cns+'pt/'+cns+'v')]
        verify('Données du graphique natif identiques au manifeste',chart_values==values)
        formulas=sum(len(ET.fromstring(z.read(n)).findall('.//{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath')) for n in slide_names)
        verify('9 équations Office Math éditables',formulas==9)
        namespace={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
        example_text=[x.text or '' for x in ET.fromstring(z.read('ppt/slides/slide9.xml')).findall('.//a:t',namespace)]
        verify('Indentation Python conservée dans le PPTX',any(x.startswith('    for c ') for x in example_text)
            and any(x.startswith('        C[i, j]') for x in example_text))
        snippet='\n'.join(x for x in example_text if any(x.lstrip().startswith(prefix) for prefix in ['C = np.zeros','for r ','for c ','i, j =','C[i, j]']))
        ast.parse(snippet)
        verify('Code de comptage extrait du PPTX syntaxiquement valide',True)
        editable_text=sum(len(ET.fromstring(z.read(n)).findall('.//a:t',namespace)) for n in slide_names)
        verify('Deck non aplati en images',editable_text>350)
    files=sorted((HERE/'apercus').glob('[0-9][0-9]_diapositive.png'))
    verify('18 rendus réels PowerPoint',len(files)==18)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23)
    for start in range(0,18,6):
        sheet=Image.new('RGB',(1920,812),(224,230,236));draw=ImageDraw.Draw(sheet)
        for pos,f in enumerate(files[start:start+6]):
            with Image.open(f) as original:
                verify('Rendu 2560×1440 non vide : '+f.name,original.size==(2560,1440) and max(ImageStat.Stat(original.convert('RGB')).stddev)>5)
                im=original.convert('RGB');im.thumbnail((620,349),Image.Resampling.LANCZOS)
            x=pos%3*640+10;y=pos//3*406+37
            sheet.paste(im,(x,y));draw.text((x,y-29),f'Diapositive {start+pos+1:02d}',font=font,fill=(20,45,69))
        sheet.save(HERE/'apercus'/f'planche_contact_{start//6+1:02d}.png',dpi=(150,150))
    pdf=HERE/'presentation_glcm_ensam_finale.pdf'
    info=subprocess.check_output(['pdfinfo',str(pdf)],text=True,encoding='utf-8',errors='replace')
    verify('PDF de 18 pages',bool(re.search(r'Pages:\s+18\b',info)))
    quality=json.loads((HERE/'validation/svg_quality_report.json').read_text(encoding='utf-8'))
    verify('Contrôle PPT Master sans erreur bloquante',quality['categories']['blocking']['count']==0)
    diff=subprocess.check_output(['git','-C',str(REPO),'diff','--name-only','HEAD'],text=True).splitlines()
    verify('Aucun fichier suivi hors présentation modifié',all(x.startswith('docs/presentation_final/') for x in diff))
    report={'checks_passed':len(checks),'checks':checks,'slides':18,'notes':18,'native_charts':len(charts),
      'native_formulas':formulas,'editable_text_runs':editable_text,'test_images_opened':0,'test_features_used':False,
      'ml_training_or_prediction_executed':False,'historical_metrics_recomputed':False,
      'pptx_sha256':hashlib.sha256(pptx.read_bytes()).hexdigest(),'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),
      'svg_advisory_warnings':quality['summary']['warnings'],
      'visual_review':'Revue visuelle par l’agent des rendus, consignée dans controle_qualite.md.'}
    (HERE/'validation/livraison.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ['checks']},ensure_ascii=False))


if __name__=='__main__':main()
