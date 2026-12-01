"""Compiler le rapport documentaire sans accéder aux images DTD ni aux modèles."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parent
BUILD = ROOT / "data" / "generated" / "rapport_glcm"


def verifier_sources() -> dict:
    """Contrôler les seules ressources documentaires, sans calcul scientifique."""
    manifest = json.loads((ROOT / "docs/audit_final/manifest_figures.json").read_text(encoding="utf-8"))
    used = []
    tex = "\n".join(p.read_text(encoding="utf-8") for p in (REPORT / "chapitres").glob("*.tex"))
    for entry in manifest["figures"]:
        path = ROOT / "docs/audit_final" / entry["fichier"]
        if entry["collection"] == "rapport" and path.name in tex:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != entry["sha256"]:
                raise ValueError(f"Figure modifiée : {path}")
            used.append({"fichier": entry["fichier"], "sha256": digest})
    if len(used) != 19:
        raise ValueError(f"19 figures attendues, {len(used)} contrôlées")
    for item in json.loads((REPORT / "template/inventaire_sources.json").read_text(encoding="utf-8")):
        path = REPORT / "template" / item["fichier"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Copie du template modifiée : {path}")
    for item in json.loads((REPORT / "sources_resultats.json").read_text(encoding="utf-8"))["sources"]:
        path = ROOT / item["fichier"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Source historique modifiée : {path}")
    return {"figures_verifiees": used, "aucune_experience_executee": True}


def lancer(command: list[str], name: str) -> None:
    result = subprocess.run(command, cwd=REPORT, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", check=False)
    (BUILD / f"{name}.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"Échec {name} ; consulter {BUILD / (name + '.txt')}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verifier-seulement", action="store_true")
    args = parser.parse_args()
    evidence = verifier_sources()
    if args.verifier_seulement:
        print("19 figures et copies du template vérifiées ; aucun calcul ML.")
        return
    for tool in ("xelatex", "bibtex"):
        if not shutil.which(tool):
            raise RuntimeError(f"Outil absent : {tool}")
    BUILD.mkdir(parents=True, exist_ok=True)
    latex = ["xelatex", "--disable-installer", "-no-shell-escape", "-interaction=nonstopmode",
             "-halt-on-error", "-file-line-error", f"-output-directory={BUILD}", "main.tex"]
    lancer(latex, "xelatex_1")
    lancer(["bibtex", str(BUILD / "main")], "bibtex")
    def pagination():
        return tuple((BUILD / f"main.{suffix}").read_bytes()
                     if (BUILD / f"main.{suffix}").exists() else b""
                     for suffix in ("aux", "toc", "lof", "lot", "out"))

    lancer(latex, "xelatex_2")
    previous = pagination()
    passes = 2
    for passes in range(3, 7):
        lancer(latex, f"xelatex_{passes}")
        current = pagination()
        if current == previous:
            break
        previous = current
    else:
        raise RuntimeError("Pagination non stabilisée après six passes XeLaTeX.")
    log = (BUILD / "main.log").read_text(encoding="utf-8", errors="replace")
    problems = re.findall(r"(?:LaTeX Warning: (?:Reference|Citation)[^\n]*undefined|"
                          r"There were undefined[^\n]*|Overfull \\[hv]box[^\n]*|"
                          r"Missing character[^\n]*|Label\(s\) may have changed[^\n]*)", log)
    if problems:
        raise RuntimeError("Contrôles de mise en page : " + " ; ".join(problems))
    pdf = BUILD / "main.pdf"
    shutil.copyfile(pdf, REPORT / "rapport_glcm.pdf")
    evidence["pdf_sha256"] = hashlib.sha256(pdf.read_bytes()).hexdigest()
    evidence["compilation"] = f"BibTeX et {passes} passes XeLaTeX ; pagination stabilisée"
    evidence["inspection_visuelle"] = "À effectuer après compilation"
    (BUILD / "verification_sources.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"PDF compilé : {REPORT / 'rapport_glcm.pdf'}")


if __name__ == "__main__":
    main()
