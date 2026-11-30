"""Four-panel educational plots; functions return a figure without showing it."""

import cv2
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from numpy.typing import NDArray

from .glcm import ANGLES, DISTANCES, LEVELS, compute_glcm
from .preprocessing import quantize_grayscale, to_grayscale


def plot_preprocessing(
    image_bgr: NDArray[np.uint8], *, distance_index: int = 0, angle_index: int = 0
) -> Figure:
    """Show original RGB, grayscale, quantization and one normalized GLCM.

    Color input is explicitly BGR, as returned by load_image. The RGB
    conversion is only for display; the source and input arrays are unchanged.
    All image/heatmap cells use nearest-neighbor display, not interpolation.
    """
    gray = to_grayscale(image_bgr)
    if image_bgr.ndim != 3 or image_bgr.shape[2] != 3:
        raise ValueError("Visualization expects a three-channel BGR image.")
    for index, size in ((distance_index, len(DISTANCES)), (angle_index, len(ANGLES))):
        if type(index) is not int or not 0 <= index < size:
            raise ValueError("GLCM index is outside the configured range.")
    quantized = quantize_grayscale(gray)
    matrix = compute_glcm(quantized)[:, :, distance_index, angle_index]
    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    fig, axes = plt.subplots(2, 2, figsize=(10, 8), layout="constrained")
    fig.suptitle("Prétraitement et matrice de cooccurrence")
    axes[0, 0].imshow(rgb, interpolation="nearest", origin="upper")
    axes[0, 0].set_title("Image originale — affichage RGB")
    axes[0, 1].imshow(gray, cmap="gray", vmin=0, vmax=255,
                      interpolation="nearest", origin="upper")
    axes[0, 1].set_title("Niveaux de gris — 0 à 255")
    quantized_plot = axes[1, 0].imshow(
        quantized, cmap="gray", vmin=0, vmax=LEVELS - 1,
        interpolation="nearest", origin="upper",
    )
    axes[1, 0].set_title("Image quantifiée — 0 à 15")
    fig.colorbar(quantized_plot, ax=axes[1, 0], ticks=[0, 1, 7, 15], label="Niveau quantifié")
    heatmap = axes[1, 1].imshow(matrix, cmap="viridis", vmin=0,
                               interpolation="nearest", origin="upper")
    angle = np.degrees(ANGLES[angle_index])
    axes[1, 1].set_title(f"GLCM symétrique normalisée — d={DISTANCES[distance_index]}, θ={angle:g}°")
    axes[1, 1].set_xlabel("Niveau du pixel voisin j")
    axes[1, 1].set_ylabel("Niveau du pixel de référence i")
    axes[1, 1].set_xticks(range(LEVELS))
    axes[1, 1].set_yticks(range(LEVELS))
    axes[1, 1].tick_params(labelsize=8)
    fig.colorbar(heatmap, ax=axes[1, 1], label="Probabilité conjointe")
    for ax in (axes[0, 0], axes[0, 1], axes[1, 0]):
        ax.set_xlabel("Colonne du pixel")
        ax.set_ylabel("Ligne du pixel")
    # Numeric overlays make the low-contrast 4x4 example readable on fixed scales.
    if gray.size <= 64:
        for ax, values, threshold in ((axes[0, 1], gray, 128), (axes[1, 0], quantized, 8)):
            for row, column in np.ndindex(values.shape):
                value = int(values[row, column])
                ax.text(column, row, str(value), ha="center", va="center",
                        color="white" if value < threshold else "black")
    if np.count_nonzero(matrix) <= 16:
        for row, column in zip(*np.nonzero(matrix)):
            value = matrix[row, column]
            axes[1, 1].text(column, row, f"{value:.2f}", ha="center", va="center", fontsize=5.5,
                            color="black" if value > matrix.max() / 2 else "white")
    return fig
