"""Audit 10A en lecture seule et collections scientifiques reproductibles.

python -m scripts.audit_final --stage preuves
python -m scripts.audit_final --stage rapport
python -m scripts.audit_final --stage presentation
python -m scripts.audit_final --stage manifeste

Choisir --output dans un dossier neuf pour reproduire les sorties. Les créations
sont exclusives. Aucun estimateur, métrique ML ou image DTD n'est exécuté ici.
"""

import argparse
import ast
from collections import Counter
import csv
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
from PIL import Image

from glcm_texture import to_grayscale, quantize_grayscale, compute_glcm, extract_glcm_features
from glcm_texture.features import FEATURE_COLUMNS, FEATURE_NAMES, texture_features

ROOT = Path(__file__).resolve().parents[1]
BASE = "d8b3124a844157d5ca5edb357654d31a2a8737f5"
BLUE, NAVY, ORANGE, TEAL = "#175CD3", "#10243A", "#A46613", "#167568"
REPORT6 = "docs/results/06_classification/"
REPORT7 = "docs/results/07_feature_selection/"
REPORT8 = "docs/results/08_four_class/"
META = "data/metadata/"
SOURCE_CODE = ["glcm_texture/preprocessing.py", "glcm_texture/glcm.py", "glcm_texture/features.py"]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def write_json(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def example():
    """Exemple nouveau, déterministe et explicitement synthétique ; pas DTD."""
    gray = np.array([[8, 8, 24, 24], [8, 40, 40, 24],
                     [40, 40, 56, 56], [8, 24, 40, 56]], dtype=np.uint8)
    q = quantize_grayscale(gray)
    c = compute_glcm(q, symmetric=False, normed=False)
    s = compute_glcm(q, normed=False)
    p = compute_glcm(q)
    offsets = {}
    for di, distance in enumerate((1, 2, 3)):
        for ai, angle in enumerate((0, 45, 90, 135)):
            dr = int(np.round(distance*np.sin(np.deg2rad(angle))))
            dc = int(np.round(distance*np.cos(np.deg2rad(angle))))
            independent = np.zeros((16, 16), dtype=int)
            for r, col in np.ndindex(q.shape):
                if 0 <= r+dr < 4 and 0 <= col+dc < 4:
                    independent[q[r, col], q[r+dr, col+dc]] += 1
            np.testing.assert_array_equal(c[:, :, di, ai], independent)
            np.testing.assert_array_equal(s[:, :, di, ai], independent+independent.T)
            np.testing.assert_allclose(p[:, :, di, ai], (independent+independent.T)/(2*independent.sum()))
            offsets[f"d{distance}_a{angle}"] = [dr, dc]
    np.testing.assert_allclose(texture_features(np.eye(2)/2), [.5, 0, 1, .25, 1, 1])
    np.testing.assert_allclose(texture_features(np.full((2, 2), .25)), [.25, .5, 0, .25, .75, 2])
    assert texture_features(np.array([[1., 0.], [0., 0.]]))[2] == 0
    tensor = extract_glcm_features(p)
    assert tensor.shape == (3, 4, 6) and len(FEATURE_COLUMNS) == 72
    np.testing.assert_allclose(tensor[:, :, 1],
                               2*tensor[:, :, 3]*(1-tensor[:, :, 2]), atol=1e-12)
    # Vérification indépendante des six formules sur la matrice pédagogique.
    matrix = p[:, :, 0, 0]
    px, py = matrix.sum(1), matrix.sum(0)
    levels = np.arange(16)
    mx, my = levels@px, levels@py
    vx = sum((i-mx)**2*px[i] for i in range(16))
    vy = sum((j-my)**2*py[j] for j in range(16))
    values = [sum(matrix[i,j]**2 for i,j in np.ndindex(matrix.shape)),
              sum((i-j)**2*matrix[i,j] for i,j in np.ndindex(matrix.shape)),
              sum((i-mx)*(j-my)*matrix[i,j] for i,j in np.ndindex(matrix.shape))/np.sqrt(vx*vy),
              vx, sum(matrix[i,j]/(1+(i-j)**2) for i,j in np.ndindex(matrix.shape)),
              -sum(x*np.log2(x) for x in matrix.flat if x > 0)]
    np.testing.assert_allclose(tensor[0,0], values)
    return gray, q, c, s, p, tensor, offsets


def inspect_evidence(output):
    output.mkdir(parents=True, exist_ok=True)
    official = read_csv(META+"dtd_split1_official_audit.csv")
    clean = read_csv(META+"dtd_split1_clean_manifest.csv")
    integ = read_json(META+"dtd_split1_clean_integrity.json")
    original = read_json(META+"dtd_split1_integrity.json")
    assert len(official) == 960 and len(clean) == 944
    assert digest(ROOT/META/"dtd_split1_clean_manifest.csv") == integ["manifest_sha256"]
    assert digest(ROOT/META/"dtd_split1_official_audit.csv") == original["metadata_csv_sha256"]
    counts = Counter((r["class_label"], r["experimental_split"]) for r in clean)
    splits = {s: sum(n for (c, p), n in counts.items() if p == s) for s in ("train", "validation", "test")}
    assert splits == {"train":315, "validation":315, "test":314}
    assert len({r["sha256"] for r in clean}) == len({r["relative_image_path"] for r in clean}) == 944
    assert {c: {s:counts[c,s] for s in splits} for c in sorted({r["class_label"] for r in clean})} == integ["clean_class_split_counts"]
    for r in clean:
        assert (ROOT/r["relative_image_path"]).is_file() and int(r["width"])>0 and int(r["height"])>0
    groups = original["duplicate_content_groups"]
    assert len(groups)==16 and sum(g["cross_split"] for g in groups)==8
    assert all(len(g["images"])==2 and all(x["path"].startswith("dotted/") for x in g["images"]) for g in groups)
    annotation_checks = {p: digest(ROOT/p)==h for p,h in integ["protected_source_sha256"].items() if p.startswith("data/raw/dtd/labels/")}
    assert len(annotation_checks)==30 and all(annotation_checks.values())
    val6, test6 = read_json(REPORT6+"validation.json"), read_json(REPORT6+"test_final.json")
    cv7, val7 = read_json(REPORT7+"train_cv.json"), read_json(REPORT7+"validation.json")
    select8, cv8, val8 = (read_json(REPORT8+n) for n in ("class_selection.json","train_comparison.json","validation.json"))
    assert tuple(val6["audit"]["feature_columns"])==FEATURE_COLUMNS
    assert val6["selected"]["parameters"]=={"C":100,"gamma":.01}
    assert val6["selected"]["scaler_audit"]["samples_seen"]==315
    assert test6["validation_report_sha256"]==digest(ROOT/REPORT6/"validation.json")
    assert val7["train_cv_sha256"]==digest(ROOT/REPORT7/"train_cv.json")
    assert cv8["class_selection_sha256"]==digest(ROOT/REPORT8/"class_selection.json")
    assert val8["train_comparison_sha256"]==digest(ROOT/REPORT8/"train_comparison.json")
    assert cv8["train_samples"]==val8["samples"]==val8["scaler_samples_seen"]==160
    assert select8["selected_classes"]==cv8["classes"]
    assert set(cv8["classes"])=={"knitted","cracked","striped","fibrous"}
    assert val8["decision"]=="B_at_or_below_70"
    csv_path = ROOT/"data/processed/dtd_split1_features.csv"
    assert digest(csv_path)==val6["audit"]["feature_csv_sha256"]==cv7["audit"]["feature_csv_sha256"]
    artifacts = {}
    for phase, rep in (("06_classification",val6),("07_feature_selection",val7),("08_four_class",val8)):
        path=ROOT/f"data/models/{phase}/selected_pipeline.pkl"
        artifacts[phase] = {"present":path.is_file(),"empreinte_conforme":path.is_file() and digest(path)==rep["model_sha256"]}
        assert artifacts[phase]["empreinte_conforme"]
    folds=cv7["outer_splits"]
    assert len(folds)==15 and len(cv7["fold_results"])==60
    for f in folds:
        assert not set(f["fit_indices"])&set(f["holdout_indices"])
        assert sorted(f["fit_indices"]+f["holdout_indices"])==list(range(315))
    for r in cv7["fold_results"]:
        assert r["scaler_samples_seen"]==r["fit_samples"]==252 and r["holdout_samples"]==63
    gray,q,c,s,p,tensor,offsets=example()
    sources={}
    for name in git("ls-files").splitlines():
        path=ROOT/name
        if path.suffix in (".py",".md",".json",".csv",".txt",".toml") and not name.startswith("docs/audit_final/"):
            item={"sha256":digest(path)}
            if path.suffix==".py":
                tree=ast.parse(path.read_text(encoding="utf-8"))
                item["fonctions"]={n.name:n.lineno for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
            sources[name]=item
    checks={"base_main":BASE,"branche_audit":git("branch","--show-current"),
        "main_local":git("rev-parse","main"),"main_distant":git("rev-parse","origin/main"),
        "branches":git("branch","-avv").splitlines(),"historique_merge":git("log","--merges","-6","--oneline").splitlines(),
        "correctif_traduction_local":git("log","--format=%H %s","origin/feat/phase09-streamlit-dashboard..feat/phase09-streamlit-dashboard").splitlines(),
        "dataset":{"chemins_officiels":960,"contenus_manifestes_uniques":944,"partitions":splits,
            "effectifs_par_classe":integ["clean_class_split_counts"],"doublons_exacts_groupes":16,"groupes_inter_partitions_officielles":8,
            "annotations_officielles_empreintes_verifiees":30,"relecture_images_test":False,
            "verification_sha_images":"Rapports historiques uniquement ; pas de nouveau hachage des images Test"},
        "artefacts":artifacts,"csv_local_empreinte_conforme":True,"conversion_caracteristiques_test":False,
        "cv_phase07":{"plis_externes":15,"scalers_par_apprentissage":252,"reserve_par_pli":63,"indicateurs_recalcules":False},
        "versions":{p:version(p) for p in ("numpy","opencv-python","scikit-image","scikit-learn","matplotlib","pillow","streamlit","pandas","pytest")},
        "sources":sources}
    assert checks["main_local"]==checks["main_distant"]==BASE
    write_json(output/"preuves_audit.json",checks)
    write_json(output/"exemple_4x4.json",{"nature":"Exemple synthétique nouveau, pas une expérience ML", "gris":gray.tolist(),"quantifie":q.tolist(),
        "decalages":offsets,"orientee_d1_a0":c[:,:,0,0].tolist(),"symetrique_d1_a0":s[:,:,0,0].tolist(),
        "normalisee_d1_a0":p[:,:,0,0].tolist(),"somme_orientee":int(c[:,:,0,0].sum()),"somme_symetrique":int(s[:,:,0,0].sum()),
        "descripteurs_d1_a0":dict(zip(FEATURE_NAMES,map(float,tensor[0,0]))),"verification_independante_douze_comptages":True})
    with (output/"ordre_72_caracteristiques.csv").open("x",encoding="utf-8",newline="") as f:
        writer=csv.writer(f);writer.writerow(["indice","nom_colonne","distance","angle_degres","descripteur"])
        for i,name in enumerate(FEATURE_COLUMNS):
            desc,d,a=name.split("_");writer.writerow([i,name,d[1:],a[1:],desc])
    rows=[]
    for family,record in val6["best_by_model"].items():
        rows.append(("06",family,"8 classes · Validation",315,"contrôle de développement",record["metrics"],None))
    rows.append(("06","SVM RBF","8 classes · Test historique",314,"évaluation finale historique consommée",test6["metrics"],None))
    for e,record in cv7["summary"].items():
        rows.append(("07",e,"8 classes · Train CV 5×3",315,"moyenne de plis dépendants",{m:v["mean"] for m,v in record.items() if m in ("f1_macro","accuracy","balanced_accuracy")},record["f1_macro"]["std"]))
    rows.append(("07","B","8 classes · Validation réutilisée",315,"contrôle secondaire",val7["metrics"],None))
    for family,record in cv8["summary"].items():
        rows.append(("08",family,"4 classes · Train CV 5 plis",160,"conditionnel à la sélection des classes",{m:v["mean"] for m,v in record.items()},record["f1_macro"]["std"]))
    rows.append(("08","SVM RBF","4 classes · Validation réutilisée",160,"contrôle secondaire, pas Test",val8["metrics"],None))
    with (output/"comparaison_resultats_historiques.csv").open("x",encoding="utf-8",newline="") as f:
        writer=csv.writer(f);writer.writerow(["phase","modele_strategie","perimetre","observations","interpretation","accuracy","precision_macro","recall_macro","f1_macro","balanced_accuracy","ecart_type_f1"])
        for phase,model,scope,n,note,metrics,sd in rows:
            writer.writerow([phase,model,scope,n,note,*[metrics.get(m,"") for m in ("accuracy","precision_macro","recall_macro","f1_macro","balanced_accuracy")],"" if sd is None else sd])


def draw_matrix(ax, matrix, title, *, zoom=False, maximum=None):
    shown=matrix[:4,:4] if zoom else matrix
    im=ax.imshow(shown,cmap="Blues",vmin=0,vmax=maximum,interpolation="nearest")
    ax.set_xticks(range(len(shown)));ax.set_yticks(range(len(shown)))
    ax.set(xlabel="Voisin j",ylabel="Référence i",title=title)
    threshold=float(shown.max())/2
    for i,j in np.ndindex(shown.shape):
        v=shown[i,j]
        if v:
                ax.text(j,i,f"{v:.3f}" if matrix.dtype.kind=="f" else str(int(v)),ha="center",va="center",fontsize=11 if zoom else 6.5,color="white" if v>threshold else NAVY)
    return im


def boxes(ax, labels, *, subtitle=None, arrows=True):
    ax.set(xlim=(0,1),ylim=(0,1));ax.axis("off")
    n=len(labels)
    for i,label in enumerate(labels):
        row,col=divmod(i,3)
        x=.03+col*.335;y=.65-row*.40
        ax.add_patch(FancyBboxPatch((x,y),.27,.22,boxstyle="round,pad=0.015",facecolor="#EBF1FA",edgecolor=BLUE,linewidth=1.5))
        ax.text(x+.135,y+.11,label,ha="center",va="center",color=NAVY)
        if arrows and col<2 and i+1<n:
            ax.annotate("",xy=(x+.32,y+.11),xytext=(x+.285,y+.11),arrowprops={"arrowstyle":"->","color":BLUE,"lw":2})
    if arrows and n>3:
        ax.annotate("",xy=(.165,.47),xytext=(.835,.64),arrowprops={"arrowstyle":"->","color":BLUE,"lw":1.5,"connectionstyle":"angle,angleA=-90,angleB=0,rad=10"})
    if subtitle:ax.text(.5,.04,subtitle,ha="center",va="center",fontsize=plt.rcParams["font.size"]*.8,color=NAVY)


def synthetic_color():
    y,x=np.mgrid[:128,:128]
    bands=(x//8)%2;checks=((x//16+y//16)%2)
    return np.stack([35+170*bands,45+130*checks,40+150*((y//12)%2)],axis=-1).astype(np.uint8)


def render(key, collection):
    slide=collection=="presentation"
    gray,q,c,s,p,tensor,_=example()
    color=synthetic_color();converted=to_grayscale(color,color_order="RGB");quantized=quantize_grayscale(converted)
    size=(16,9) if slide else (11,6.5)
    fig=plt.figure(figsize=size,layout="constrained")
    if key in ("architecture","chaine","classification","signature"):
        ax=fig.subplots()
        labels={"architecture":["DTD · manifestes\n944 contenus uniques","Prétraitement\nBGR → gris → 16 niveaux","GLCM\n16 × 16 × 3 × 4","Six descripteurs\n72 entrées ordonnées","SVM / forêt\nprotocoles historiques","Streamlit\n8 pages · inférence seule"],
            "chaine":["Image couleur","Niveaux de gris","Quantification · 16","GLCM · 12 matrices","6 descripteurs × 12","Classification"],
            "classification":["Train · 315\nAjustement exclusif","SVM : scaler + RBF\n12 configurations","Forêt · 200 arbres\n6 configurations","Validation · 315\nChoix par F1 macro","SVM retenu\nC=100 ; gamma=0,01","Test · 314\nUne évaluation historique"],
            "signature":["ASM · concentration","Contraste · différences","Corrélation · dépendance","Variance · marge lignes","IDM · homogénéité","Entropie · bits"]}[key]
        if key=="classification":
            ax.set(xlim=(0,1),ylim=(0,1));ax.axis("off")
            nodes=[(.03,.58,"Train · 315\nAjustement exclusif"),(.38,.75,"SVM : scaler + RBF\n12 configurations"),(.38,.41,"Forêt · 200 arbres\n6 configurations"),
                   (.72,.58,"Validation · 315\nChoix par F1 macro"),(.72,.12,"SVM retenu\nC=100 ; gamma=0,01"),(.03,.12,"Test · 314\nUne évaluation historique")]
            for x,y,label in nodes:
                ax.add_patch(FancyBboxPatch((x,y),.25,.17,boxstyle="round,pad=0.01",facecolor="#EBF1FA",edgecolor=BLUE))
                ax.text(x+.125,y+.085,label,ha="center",va="center",fontsize=11)
            for start,end in [((.29,.67),(.37,.83)),((.29,.65),(.37,.50)),((.64,.83),(.71,.69)),((.64,.50),(.71,.64)),((.845,.56),(.845,.31)),((.71,.205),(.29,.205))]:
                ax.annotate("",xy=end,xytext=start,arrowprops={"arrowstyle":"->","color":BLUE,"lw":1.8})
            ax.text(.5,.025,"Modèles comparés en parallèle ; aucun ajustement sur Validation ou Test.",ha="center",fontsize=11)
        else:
            boxes(ax,labels,arrows=key!="signature",subtitle="Six calculs sur chaque matrice · 6 × 3 distances × 4 orientations = 72 entrées" if key=="signature" else "Aucun ajustement sur Validation ou Test ; aucune nouvelle expérience pendant l’audit.")
        fig.suptitle({"architecture":"Architecture réelle du projet","chaine":"De l’image à la classe de texture","classification":"Protocole historique à huit classes","signature":"Une signature de 72 caractéristiques"}[key],fontweight="bold")
    elif key in ("rgb","gris","quantification","pretraitement"):
        panels=[(color,"RGB · 128 × 128",None),(converted,"Gris OpenCV · 0–255",255),(quantized,"Quantification · I // 16",15)]
        if key!="pretraitement":panels=[panels[("rgb","gris","quantification").index(key)]]
        axes=fig.subplots(1,len(panels),squeeze=False)[0]
        for ax,(im,title,maximum) in zip(axes,panels):
            ax.imshow(im,interpolation="nearest",**({} if maximum is None else {"cmap":"gray","vmin":0,"vmax":maximum}))
            ax.set(title=title,xlabel="Colonne (pixel)",ylabel="Ligne (pixel)")
        fig.suptitle("Exemple synthétique déterministe · aucune image DTD",fontweight="bold")
    elif key=="comptage":
        axes=fig.subplots(1,3,gridspec_kw={"width_ratios":[1,1,1.2]})
        for ax,array,title in zip(axes[:2],(gray,q),("Gris uint8","Quantification I // 16")):
            ax.imshow(array,cmap="gray",vmin=0,vmax=255 if title.startswith("Gris") else 15,interpolation="nearest")
            ax.set_xticks(range(4));ax.set_yticks(range(4));ax.set_title(title)
            for r,col in np.ndindex(array.shape):
                ax.text(col,r,str(array[r,col]),ha="center",va="center",color="white")
        for r in range(4):
            for col in range(3):axes[1].annotate("",xy=(col+.78,r),xytext=(col+.22,r),arrowprops={"arrowstyle":"->","color":"#FFCC70","lw":1.3})
        axes[2].axis("off")
        pairs=Counter((int(q[r,col]),int(q[r,col+1])) for r in range(4) for col in range(3))
        text="d = 1 ; angle = 0°\nDécalage (ligne, colonne) = (0, +1)\n\n12 paires orientées valides\n\n"+"\n".join(f"{pair} : {n} occurrence(s)" for pair,n in sorted(pairs.items()))
        axes[2].text(0,.95,text,va="top",fontsize=12)
        fig.suptitle("Exemple synthétique 4 × 4 · compter avant de symétriser",fontweight="bold")
    elif key in ("orientee","symetrique","normalisee"):
        values={"orientee":c,"symetrique":s,"normalisee":p}[key][:,:,0,0]
        ax=fig.subplots();im=draw_matrix(ax,values,{"orientee":"C : comptages orientés · somme = 12","symetrique":"C + Cᵀ : diagonale doublée · somme = 24","normalisee":"P = (C + Cᵀ) / 24 · somme = 1"}[key])
        fig.colorbar(im,ax=ax,label="Probabilité" if key=="normalisee" else "Effectif")
        fig.suptitle("Exemple synthétique 4 × 4 · d=1, 0° · matrice complète 16 × 16",fontsize=14)
    elif key in ("directions","cooccurrence"):
        if key=="directions":fig.set_size_inches(10,8.5)
        axes=fig.subplots(2,2).flat
        axes=list(axes)
        if key=="directions":
            for ai,(ax,angle) in enumerate(zip(axes,(0,45,90,135))):draw_matrix(ax,p[:,:,0,ai],f"{angle}° · d=1",zoom=True,maximum=float(p[:,:,0,:].max()))
            title="Quatre directions · même échelle de couleur, probabilités"
        else:
            axes[0].imshow(q,cmap="gray",vmin=0,vmax=15,interpolation="nearest");axes[0].set_title("Image quantifiée")
            axes[0].set_xticks(range(4));axes[0].set_yticks(range(4))
            for r,col in np.ndindex(q.shape):axes[0].text(col,r,str(q[r,col]),color="white",ha="center",va="center")
            draw_matrix(axes[1],c[:,:,0,0],"Orientée · 12 paires",zoom=True)
            draw_matrix(axes[2],s[:,:,0,0],"Symétrique · somme 24",zoom=True)
            draw_matrix(axes[3],p[:,:,0,0],"Normalisée · somme 1",zoom=True)
            title="Construire la GLCM · exemple synthétique, d=1 et 0°"
        fig.suptitle(title,fontweight="bold")
        fig.supxlabel("Zoom sur le support occupé 0–3 ; le calcul conserve les matrices complètes 16 × 16.",fontsize=13 if slide else 10)
    elif key=="descripteurs":
        axes=fig.subplots(2,3).flat
        formulas=[r"$\sum P(i,j)^2$",r"$\sum(i-j)^2P(i,j)$",r"$\mathrm{cov}(i,j)/(\sigma_x\sigma_y)$",r"$\sum(i-\mu_x)^2P(i,j)$",r"$\sum P(i,j)/(1+(i-j)^2)$",r"$-\sum_{P>0}P\log_2P$"]
        notes=["Concentration ; pas √ASM","Écarts entre voisins","Convention 0 si marge constante","Variance marginale des lignes","Poids près de la diagonale","Incertitude en bits ; 0 log 0 = 0"]
        for k,ax in enumerate(axes):
            ax.axis("off");ax.text(.05,.86,["ASM","CONTRASTE","CORRÉLATION","VARIANCE","IDM","ENTROPIE"][k],fontweight="bold",color=BLUE,fontsize=17)
            ax.text(.05,.58,formulas[k],fontsize=17);ax.text(.05,.31,f"Valeur : {tensor[0,0,k]:.6f}",fontsize=15)
            ax.text(.05,.10,notes[k],fontsize=10)
        fig.suptitle("Six descripteurs · matrice synthétique normalisée d=1, 0°",fontweight="bold")
    elif key=="vecteur":
        ax=fig.subplots();ax.axis("off")
        table=ax.table(cellText=[[f"{v:.4f}" for v in row] for row in tensor.reshape(12,6)],colLabels=FEATURE_NAMES,
            rowLabels=[f"d={d} ; {a}°" for d in (1,2,3) for a in (0,45,90,135)],loc="center",cellLoc="center",bbox=(.13,.14,.86,.76))
        table.auto_set_font_size(False);table.set_fontsize(11)
        ax.text(.5,.04,"Ordre C : distance → angle → descripteur · (3,4,6) → 72\nPremière : asm_d1_a0 ; dernière : entropy_d3_a135",ha="center",fontsize=12)
        fig.suptitle("Vecteur synthétique de 72 valeurs · unités différentes selon le descripteur",fontsize=14)
    elif key=="partitions":
        clean=read_csv(META+"dtd_split1_clean_manifest.csv");n=Counter(r["experimental_split"] for r in clean)
        ax=fig.subplots();bars=ax.bar(["Train","Validation","Test réservé"],[n[s] for s in ("train","validation","test")],color=[BLUE,ORANGE,TEAL])
        ax.bar_label(bars,padding=8);ax.set(ylim=(0,390),ylabel="Images uniques selon SHA-256")
        fig.suptitle("944 images · huit classes · partitions conservées",fontweight="bold")
        fig.supxlabel("dotted : 35 / 35 / 34 ; les sept autres classes : 40 / 40 / 40. Aucun doublon exact inter-partitions.",fontsize=14)
    elif key in ("resultats8","selection","quatre"):
        ax=fig.subplots()
        if key=="selection":
            r=read_json(REPORT7+"train_cv.json");names=["A · 72","B · 60","C · 13–18","D · 20–60"]
            vals=[r["summary"][e]["f1_macro"]["mean"]*100 for e in "ABCD"]
            sd=[r["summary"][e]["f1_macro"]["std"]*100 for e in "ABCD"]
            title="Sélection sur Train · F1 macro, moyenne ± écart-type"
            foot="15 plis dépendants (5 × 3), pas un IC. B : Validation 49,92 %, référence 51,05 % ; gain non confirmé."
        elif key=="quatre":
            r=read_json(REPORT8+"train_comparison.json")
            names=["SVM · Train CV","Forêt · Train CV"]
            vals=[r["summary"][e]["accuracy"]["mean"]*100 for e in ("svm","forest")]
            sd=[r["summary"][e]["accuracy"]["std"]*100 for e in ("svm","forest")]
            title="Quatre classes · 160 Train · cinq plis conditionnels"
            foot="SVM Validation : 62,50 %, F1 62,86 %, 100/160. Seuil >70 % non atteint. Pas d’amélioration prouvée à huit classes."
        else:
            r=read_json(REPORT6+"validation.json")["best_by_model"]
            names=["SVM · Validation","Forêt · Validation"]
            vals=[r[e]["metrics"]["accuracy"]*100 for e in ("svm_rbf","random_forest")];sd=None
            title="Huit classes · comparaison sur les 315 Validation"
            foot="Test historique SVM seul : exactitude 53,50 %, F1 macro 52,91 % (314 images). Aucun score Test de la forêt."
        bars=ax.bar(names,vals,yerr=sd,capsize=8,color=[BLUE,ORANGE,TEAL,"#75559D"][:len(names)],edgecolor="white")
        ax.bar_label(bars,labels=[f"{v:.2f} %".replace(".",",") for v in vals],padding=35 if sd else 8)
        ax.set(ylim=(0,100),ylabel="F1 macro (%)" if key=="selection" else "Exactitude (%)")
        fig.suptitle(title,fontweight="bold");fig.supxlabel(foot,fontsize=13)
    else:
        raise ValueError(key)
    return fig


# nom, clé de rendu (ou PNG source), description, emplacement, limite
RAPPORT = [
    ("01_architecture_generale","architecture","Architecture et flux réellement implémentés","Architecture","Schéma explicatif nouveau, pas une capture."),
    ("02_distribution_dataset","docs/screenshots/06_classification/distribution_des_classes.png","Effectifs des huit classes par partition","Dataset","Métadonnées historiques ; aucune image Test ouverte."),
    ("03_image_originale_rgb","rgb","Texture géométrique RGB synthétique","Prétraitement","Exemple sans label, distinct de la texture sinusoïdale de Streamlit."),
    ("04_conversion_niveaux_gris","gris","Conversion RGB explicite par la fonction existante","Prétraitement","Perte chromatique établie, effet sur accuracy non mesuré."),
    ("05_quantification_16_niveaux","quantification","Division entière des intensités par 16","Prétraitement","Échelle 0–15 fixe ; aucun étirement ni filtre de netteté."),
    ("06_comptage_paires_pixels","comptage","Image 4×4 et douze couples horizontaux orientés","Construction GLCM","Exemple synthétique ; pas encore symétrisé."),
    ("07_glcm_orientee","orientee","Comptages de la GLCM orientée","Construction GLCM","16×16 complète ; seuls les niveaux 0–3 sont occupés."),
    ("08_glcm_symetrique","symetrique","C + Cᵀ, diagonale comprise","Construction GLCM","La somme double : 12 devient 24."),
    ("09_glcm_normalisee","normalisee","Matrice symétrique divisée par sa somme","Construction GLCM","Somme unitaire par configuration, pas normalisation globale du tenseur."),
    ("10_comparaison_directions","directions","Quatre orientations du même exemple","Construction GLCM","Zoom 0–3 explicitement indiqué ; même échelle de couleur."),
    ("11_six_descripteurs","descripteurs","Formules, conventions et valeurs synthétiques","Caractéristiques","ASM n'est pas Energy ; entropie en bits."),
    ("12_vecteur_72_caracteristiques","vecteur","Douze configurations × six valeurs, ordre stable","Caractéristiques","Valeurs pédagogiques, pas les caractéristiques d'images Test."),
    ("13_architecture_classification","classification","Train, candidats, Validation et Test historique","Méthodologie ML","Pas de CV en phase 06 ; pas de nouvel entraînement."),
    ("14_comparaison_modeles","docs/screenshots/06_classification/comparaison_modeles_validation.png","Comparaison historique SVM et forêt sur Validation","Résultats huit classes","Validation sert à sélectionner parmi 18 configurations."),
    ("15_matrice_confusion_8_classes","docs/screenshots/06_classification/matrice_confusion_test_final.png","Confusion historique du SVM sur 314 Test","Résultats huit classes","Copie binaire vérifiée ; aucune nouvelle prédiction ni métrique."),
    ("16_comparaison_selection_caracteristiques","docs/screenshots/07_feature_selection/comparaison_quatre_experiences.png","Quatre stratégies sur les mêmes plis Train","Sélection de caractéristiques","Écarts-types de plis dépendants, pas intervalles de confiance."),
    ("17_experience_quatre_classes","docs/screenshots/08_four_class/comparaison_modeles_train.png","SVM et forêt sur 160 Train retenus","Expérience complémentaire","CV conditionnelle à une sélection préalable des classes sur Train."),
    ("18_matrice_confusion_quatre_classes","docs/screenshots/08_four_class/matrice_confusion_validation.png","Confusion Validation quatre classes","Expérience complémentaire","Contrôle de développement réutilisé ; 100/160, seuil non atteint."),
    ("19_interface_streamlit","docs/screenshots/09_streamlit/01_dashboard.png","Vraie capture de l'accueil Streamlit, phase 09","Implémentation Streamlit","Capture existante sélectionnée, pas nouvelle capture ; résolution native conservée."),
]
PRESENTATION = [
    ("01_chaine_traitement","chaine","Six étapes du pipeline","Diapositive 2","Schéma explicatif, sans nouveau résultat."),
    ("02_donnees_et_partitions","partitions","944 contenus et trois partitions","Diapositive 3","SHA-256 ne prouve pas l'absence de quasi-doublons."),
    ("03_comparaison_pretraitement","pretraitement","RGB, gris et quantification côte à côte","Diapositive 4","Image synthétique, aucune photo Test."),
    ("04_comprendre_cooccurrence","cooccurrence","Quatre étapes de construction de la GLCM","Diapositive 5","Zoom du support 0–3 dans les matrices calculées 16×16."),
    ("05_descripteurs_et_vecteur","signature","Six descripteurs et signature de 72 valeurs","Diapositive 6","Noms et dimensions du pipeline conservés."),
    ("06_resultats_huit_classes","resultats8","Comparaison Validation et rappel distinct du Test SVM","Diapositive 7","Aucun Test forêt ; les deux partitions ne sont pas mélangées."),
    ("07_selection_caracteristiques","selection","F1 Train CV et absence de confirmation Validation","Diapositive 8","Écarts-types de plis dépendants, pas IC."),
    ("08_experience_quatre_classes","quatre","Comparaison Train et contrôle secondaire quatre classes","Diapositive 9","Le résultat ne prouve pas un gain sur la tâche à huit classes."),
    ("09_application_streamlit","docs/screenshots/09_streamlit/01_dashboard.png","Vraie interface de démonstration","Diapositive 10","Réemploi explicite de la capture historique, pas de capture fabriquée."),
]


def selected_sources(key):
    if key.endswith(".png"):
        if "09_streamlit" in key:
            return [key,"docs/screenshots/09_streamlit/manifest_captures.json","docs/results/09_streamlit/verification.json"]
        if "07_feature_selection" in key:
            return [key,"docs/screenshots/07_feature_selection/manifest_figures.json",REPORT7+"train_cv.json"]
        if "08_four_class" in key:
            return [key,"docs/screenshots/08_four_class/manifest_figures.json",REPORT8+("validation.json" if "confusion" in key else "train_comparison.json")]
        return [key,"docs/screenshots/manifest_figures.json",REPORT6+("test_final.json" if "test_final" in key else "validation.json")]
    if key in ("architecture","chaine"):
        return [*SOURCE_CODE,"app.py","glcm_texture/classification.py",META+"dtd_split1_clean_manifest.csv"]
    if key in ("resultats8","classification"):return [REPORT6+"validation.json",REPORT6+"test_final.json","glcm_texture/classification.py"]
    if key=="selection":return [REPORT7+"train_cv.json",REPORT7+"validation.json",REPORT6+"validation.json"]
    if key=="quatre":return [REPORT8+"train_comparison.json",REPORT8+"validation.json"]
    if key=="partitions":return [META+"dtd_split1_clean_manifest.csv"]
    return SOURCE_CODE


def catalogue(output, collection):
    rows=[]
    for name,key,desc,place,limit in RAPPORT if collection=="rapport" else PRESENTATION:
        path=output/collection/(name+".png")
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            width,height=im.size;dpi=im.info.get("dpi")
        rows.append({"fichier":path.relative_to(output).as_posix(),"collection":collection,"largeur":width,"hauteur":height,
            "dpi":list(dpi) if dpi else None,"sha256":digest(path),"description":desc,"objectif_scientifique":desc,
            "emplacement_recommande":place,"limite_interpretation":limit,
            "nature":"capture réelle historique sélectionnée" if "09_streamlit" in key else "figure historique sélectionnée" if key.endswith(".png") else "illustration explicative nouvelle",
            "sources":{p:digest(ROOT/p) for p in selected_sources(key)},
            "methode_generation":"copie binaire sans retouche" if key.endswith(".png") else f"python -m scripts.audit_final --stage {collection} ; rendu {key}",
            "script_sha256":digest(Path(__file__))})
    return rows


def build_collection(output, collection):
    target=output/collection
    if target.exists():raise FileExistsError(f"Dossier existant, choisir une sortie neuve : {target}")
    target.mkdir(parents=True)
    style={"font.family":"DejaVu Sans","font.size":19 if collection=="presentation" else 12,
        "axes.titlesize":19 if collection=="presentation" else 13,"axes.labelsize":18 if collection=="presentation" else 12,
        "text.color":NAVY,"axes.labelcolor":NAVY,"axes.spines.top":False,"axes.spines.right":False,"figure.facecolor":"white"}
    with plt.rc_context(style):
        for name,key,*_ in RAPPORT if collection=="rapport" else PRESENTATION:
            path=target/(name+".png")
            if key.endswith(".png"):
                with path.open("xb") as stream:stream.write((ROOT/key).read_bytes())
                assert digest(path)==digest(ROOT/key)
            else:
                fig=render(key,collection)
                try:
                    with path.open("xb") as stream:fig.savefig(stream,format="png",dpi=160 if collection=="presentation" else 300)
                finally:plt.close(fig)
    rows=catalogue(output,collection)
    text=[f"# Collection {'du rapport' if collection=='rapport' else 'de soutenance'} — illustrations vérifiées", "",
          "Sélection préparatoire, sans rédaction du rapport ni création de PowerPoint. Les emplacements sont indicatifs, à adapter au modèle ENSAM officiel qui n'a pas encore été fourni.","",
          "Les copies historiques restent identiques octet par octet. Les nouveaux exemples sont synthétiques et déterministes. Aucune image Test n'est ouverte. Aucun score ML n'est recalculé. Les figures nouvelles du rapport sont exportées à 300 dpi ; celles de présentation à 2560 × 1440 pixels (160 dpi). La capture conserve sa résolution native, sans lui attribuer artificiellement 300 dpi.","",
          "## Inventaire commenté",""]
    for r in rows:
        text += [f"### {Path(r['fichier']).name}","",f"![{r['description']}]({Path(r['fichier']).name})","",
            f"- **Description et objectif :** {r['description']}.",f"- **Emplacement conseillé :** {r['emplacement_recommande']}.",
            f"- **Source :** "+", ".join(f"[{p}]({Path(os.path.relpath(ROOT/p,target)).as_posix()})" for p in r['sources'])+".",
            f"- **Nature :** {r['nature']}.",f"- **Interprétation et limite :** {r['limite_interpretation']}",""]
    text += ["## Reproduction", "",f"`python -m scripts.audit_final --stage {collection} --output data/generated/10a_audit/reproduction`", "",
             "Choisir un dossier neuf. Le script refuse les dossiers de collection existants. Les mêmes sources figées sont utilisées ; aucune étape d'expérience ML n'est appelée.", ""]
    with (target/"README.md").open("x",encoding="utf-8",newline="\n") as stream:stream.write("\n".join(text))


def verify_historical_figures():
    verified=[]
    for folder in ("", "07_feature_selection/", "08_four_class/"):
        path=ROOT/"docs/screenshots"/folder/"manifest_figures.json"
        manifest=json.loads(path.read_text(encoding="utf-8"))
        for row in manifest["figures"]:
            source=path.parent/row["path"]
            assert digest(source)==row["sha256"],source
            with Image.open(source) as image:image.verify()
            verified.append(source.relative_to(ROOT).as_posix())
    capture=read_json("docs/screenshots/09_streamlit/manifest_captures.json")
    for row in capture["captures"]:
        source=ROOT/"docs/screenshots/09_streamlit"/row["file"]
        assert digest(source)==row["sha256"],source
        with Image.open(source) as image:image.verify()
        verified.append(source.relative_to(ROOT).as_posix())
    return verified


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage",choices=("preuves","rapport","presentation","manifeste"),required=True)
    parser.add_argument("--output",type=Path,default=Path("docs/audit_final"))
    args=parser.parse_args();output=args.output.resolve()
    assert output.is_relative_to(ROOT) and not output.is_relative_to(ROOT/"data/raw")
    if args.stage=="preuves":inspect_evidence(output)
    elif args.stage in ("rapport","presentation"):build_collection(output,args.stage)
    else:
        historical=verify_historical_figures()
        rows=catalogue(output,"rapport")+catalogue(output,"presentation")
        assert len(rows)==28 and all(r["largeur"]>=1920 for r in rows)
        write_json(output/"manifest_figures.json",{"base_main":BASE,"auteur_verification":"Audit automatisé Codex ; validation finale des étudiants requise", "figures":rows,
            "figures_historiques_verifiees":historical,"nouvelle_evaluation_ml":False,
            "sources_historiques":"Rapports existants ; aucun calcul de prédiction ni métrique historique.",
            "reproduction":"python -m scripts.audit_final --stage preuves|rapport|presentation|manifeste --output DOSSIER_NEUF"})
    print(f"Étape {args.stage} terminée : {output}")


if __name__=="__main__":main()
