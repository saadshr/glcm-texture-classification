"""Run with python -m examples.glcm_demo, optionally --no-show --output PATH."""

import argparse
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

from glcm_texture import compute_glcm, quantize_grayscale, to_grayscale
from glcm_texture.visualization import plot_preprocessing


def synthetic_image() -> np.ndarray:
    """A 4x4 BGR uint8 image; every grayscale row is [0, 0, 16, 16]."""
    gray = np.tile(np.array([0, 0, 16, 16], dtype=np.uint8), (4, 1))
    return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-show", action="store_true", help="Do not open a GUI window")
    parser.add_argument("--output", type=Path, help="Save a new PNG without replacing existing files")
    args = parser.parse_args()
    if args.output and args.output.suffix.lower() != ".png":
        parser.error("--output must end with .png")
    if args.output and args.output.exists():
        parser.error("Refusing to overwrite an existing output")
    bgr = synthetic_image()
    gray = to_grayscale(bgr)
    quantized = quantize_grayscale(gray)
    directed = compute_glcm(quantized, symmetric=False, normed=False)
    symmetric = compute_glcm(quantized, normed=False)
    normalized = compute_glcm(quantized)
    print("Image en niveaux de gris :\n", gray)
    print("Quantification I // 16 :\n", quantized)
    print("Paires horizontales par ligne : (0, 0), (0, 1), (1, 1)")
    print("GLCM orientée C, bloc [0:2, 0:2], d=1, angle=0 :\n", directed[:2, :2, 0, 0])
    print("GLCM symétrique C + C.T :\n", symmetric[:2, :2, 0, 0])
    print("GLCM symétrique normalisée :\n", normalized[:2, :2, 0, 0])
    print("Sommes :", directed[:, :, 0, 0].sum(), symmetric[:, :, 0, 0].sum())
    print("Dimensions :", normalized.shape)
    print("Somme de chaque matrice :\n", normalized.sum(axis=(0, 1)))
    fig = plot_preprocessing(bgr)
    try:
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("xb") as stream:
                fig.savefig(stream, format="png", dpi=160)
        if not args.no_show:
            plt.show()
    finally:
        plt.close(fig)


if __name__ == "__main__":
    main()
