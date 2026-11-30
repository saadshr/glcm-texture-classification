"""Fixed 16-level, 3-distance, 4-angle GLCMs using scikit-image."""

import numpy as np
from numpy.typing import NDArray
from skimage.feature import graycomatrix

from .preprocessing import LEVELS, validate_grayscale

DISTANCES = (1, 2, 3)
ANGLES = (0.0, np.pi / 4, np.pi / 2, 3 * np.pi / 4)


def compute_glcm(
    quantized: NDArray[np.uint8], *, symmetric: bool = True, normed: bool = True
) -> NDArray:
    """Return G[i, j, distance_index, angle_index], shape (16, 16, 3, 4).

    Rows in the image increase downwards. scikit-image rounds d*sin(theta)
    and d*cos(theta) to integer row/column offsets. Only in-bounds pairs count.
    symmetric=True computes C + C.T (including doubling diagonal counts).
    normed=True divides each of the twelve matrices by its own count sum.

    A minimum 4x4 extent ensures nonempty pair sets for every configured
    offset, including horizontal and vertical distance 3. Smaller inputs are
    rejected rather than returning empty matrices that cannot sum to one.
    """
    validate_grayscale(quantized)
    if quantized.max() >= LEVELS:
        raise ValueError("Quantized values must be in [0, 15]; quantize grayscale data first.")
    if min(quantized.shape) < max(DISTANCES) + 1:
        raise ValueError("Image must have at least 4 rows and 4 columns for all configured offsets.")
    if not isinstance(symmetric, bool) or not isinstance(normed, bool):
        raise TypeError("symmetric and normed must be bool values.")
    return graycomatrix(
        quantized, distances=DISTANCES, angles=ANGLES, levels=LEVELS,
        symmetric=symmetric, normed=normed,
    )
