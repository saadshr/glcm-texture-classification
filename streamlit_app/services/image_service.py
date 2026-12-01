"""Adaptateur mémoire OpenCV et calculs historiques, sans écriture d'image."""

import hashlib
import io
from pathlib import Path
import warnings

import cv2
import numpy as np
from PIL import Image
import streamlit as st

from glcm_texture import load_image, to_grayscale, quantize_grayscale, compute_glcm, extract_glcm_features
from glcm_texture.features import FEATURE_COLUMNS
from streamlit_app.config import MAX_BYTES, MAX_PIXELS, ROOT


def decode_upload(content, filename, forbidden_hashes=frozenset()):
    if Path(filename).suffix.lower() not in (".png", ".jpg", ".jpeg"):
        raise ValueError("Format refusé : choisir une image JPG, JPEG ou PNG.")
    if not content or len(content) > MAX_BYTES:
        raise ValueError("L'image doit contenir entre 1 octet et 8 Mio.")
    if hashlib.sha256(content).hexdigest() in forbidden_hashes:
        raise ValueError("Cette image correspond au Test historique réservé ; son analyse est bloquée.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(content)) as image:
                if image.format not in ("PNG", "JPEG"):
                    raise ValueError("Le contenu ne correspond pas à un fichier JPEG ou PNG.")
                if min(image.size) < 4 or image.width*image.height > MAX_PIXELS:
                    raise ValueError("Dimensions autorisées : au moins 4 × 4 et au plus 4 millions de pixels.")
                image.verify()
        bgr = cv2.imdecode(np.frombuffer(content, np.uint8), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
        raise ValueError("Image trop grande pour une analyse interactive sûre.") from error
    except (OSError, SyntaxError, cv2.error) as error:
        raise ValueError("Image illisible ou corrompue.") from error
    if bgr is None or bgr.dtype != np.uint8 or bgr.ndim != 3 or bgr.shape[2] != 3:
        raise ValueError("Impossible de décoder une image couleur sur 8 bits.")
    return bgr


@st.cache_data(max_entries=2, show_spinner=False)
def synthetic_png():
    """Texture pédagogique déterministe, sans label de vérité terrain."""
    y, x = np.mgrid[:256, :256]
    base = 126+48*np.sin(x*.23)+35*np.cos(y*.21)+18*np.sin((x+y)*.13)
    rgb = np.stack([base, base*.86+17*np.sin(y*.09), base*.68+28*np.cos(x*.07)], axis=-1)
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    stream = io.BytesIO()
    Image.fromarray(rgb).save(stream, format="PNG")
    return stream.getvalue()


@st.cache_data(max_entries=8, show_spinner=False)
def analyze(content, filename, forbidden_hashes=frozenset()):
    bgr = decode_upload(content, filename, forbidden_hashes)
    gray = to_grayscale(bgr)
    quantized = quantize_grayscale(gray)
    directed = compute_glcm(quantized, symmetric=False, normed=False)
    symmetric = compute_glcm(quantized, symmetric=True, normed=False)
    normalized = compute_glcm(quantized)
    tensor = extract_glcm_features(normalized)
    vector = tensor.ravel(order="C")
    if vector.shape != (72,) or not np.isfinite(vector).all():
        raise ValueError("Le calcul n'a pas produit les 72 caractéristiques finies attendues.")
    return {"rgb": cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), "gray": gray, "quantized": quantized,
            "directed": directed, "symmetric": symmetric, "normalized": normalized,
            "tensor": tensor, "vector": vector, "columns": FEATURE_COLUMNS,
            "sha256": hashlib.sha256(content).hexdigest()}


@st.cache_data(max_entries=24, show_spinner=False)
def _read_preview(path, stamp):
    return cv2.cvtColor(load_image(path), cv2.COLOR_BGR2RGB)


def preview(relative_path, root=ROOT):
    from streamlit_app.services.data_service import preview_path, file_stamp
    path = preview_path(relative_path, root)
    return _read_preview(str(path), file_stamp(path))
