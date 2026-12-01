"""Accès borné aux métadonnées et résultats ; jamais au CSV de caractéristiques."""

import csv
import hashlib
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from streamlit_app.config import REPORT_PATHS, ROOT


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def file_stamp(path):
    path = Path(path)
    return (path.stat().st_mtime_ns, path.stat().st_size) if path.is_file() else None


@st.cache_data(max_entries=24, show_spinner=False)
def _read_json(path, stamp):
    with Path(path).open(encoding="utf-8") as stream:
        return json.load(stream)


def report(name, root=ROOT):
    if name not in REPORT_PATHS:
        raise ValueError("Rapport inconnu.")
    path = Path(root) / REPORT_PATHS[name]
    stamp = file_stamp(path)
    if stamp is None:
        raise FileNotFoundError("Rapport historique indisponible : "+REPORT_PATHS[name])
    return _read_json(str(path), stamp)


@st.cache_data(max_entries=4, show_spinner=False)
def _manifest(path, stamp):
    with Path(path).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    fields = {"relative_image_path", "class_label", "experimental_split", "sha256", "width", "height"}
    if not rows or not fields.issubset(rows[0]):
        raise ValueError("Le manifeste ne possède pas les champs attendus.")
    frame = pd.DataFrame(rows)
    if len(frame) != 944 or frame.sha256.nunique() != 944:
        raise ValueError("Le manifeste ne correspond pas aux 944 contenus uniques.")
    frame[["width", "height"]] = frame[["width", "height"]].astype(int)
    return frame


def manifest(root=ROOT):
    path = Path(root) / "data/metadata/dtd_split1_clean_manifest.csv"
    stamp = file_stamp(path)
    if stamp is None:
        raise FileNotFoundError("Manifeste expérimental indisponible.")
    return _manifest(str(path), stamp)


def class_distribution(frame):
    return (frame.groupby(["class_label", "experimental_split"]).size().unstack(fill_value=0)
            .reindex(columns=["train", "validation", "test"], fill_value=0))


def test_hashes(root=ROOT):
    frame = manifest(root)
    return frozenset(frame.loc[frame.experimental_split == "test", "sha256"])


def preview_path(relative_path, root=ROOT):
    """Résout uniquement un chemin Train connu, jamais une image Test."""
    root = Path(root).resolve()
    rows = manifest(root)
    match = rows.loc[rows.relative_image_path == relative_path]
    if len(match) != 1 or match.iloc[0].experimental_split != "train":
        raise ValueError("Seuls les aperçus Train sont autorisés.")
    path = (root / relative_path).resolve()
    if not path.is_relative_to(root / "data/raw/dtd/images"):
        raise ValueError("Chemin d'aperçu hors du dataset.")
    if not path.is_file():
        raise FileNotFoundError("Image locale absente : les images DTD ne sont pas distribuées avec Git.")
    if digest(path) != match.iloc[0].sha256:
        raise ValueError("L'empreinte de l'aperçu ne correspond pas au manifeste.")
    return path
