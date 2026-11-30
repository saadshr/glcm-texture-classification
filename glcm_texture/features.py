"""Six NumPy texture descriptors; entropy is in bits and variance is row-marginal.

Inputs are square, nonnegative, finite probability matrices. A sum within
1e-8 of one is accepted for floating-point roundoff; inputs are never silently
renormalized. Constant row or column marginals have correlation 0.0.
"""

import numpy as np
from numpy.typing import ArrayLike, NDArray

from .glcm import ANGLES, DISTANCES, LEVELS

FEATURE_NAMES = ("asm", "contrast", "correlation", "variance", "idm", "entropy")
NORMALIZATION_ATOL = 1e-8


def _real_array(values: ArrayLike) -> NDArray[np.float64]:
    array = np.asarray(values)
    if not (np.issubdtype(array.dtype, np.integer) or np.issubdtype(array.dtype, np.floating)):
        raise TypeError("Probabilities must be real numeric values, not bool, complex or strings.")
    if not np.isfinite(array).all():
        raise ValueError("Probabilities must be finite.")
    if (array < 0).any() or (array > 1).any():
        raise ValueError("Probabilities must be in [0, 1].")
    return np.asarray(array, dtype=np.float64)


def _probability_matrix(matrix: ArrayLike) -> NDArray[np.float64]:
    p = _real_array(matrix)
    if p.ndim != 2 or p.shape[0] == 0 or p.shape[0] != p.shape[1]:
        raise ValueError("Expected a nonempty square 2-D probability matrix.")
    if not np.isclose(p.sum(), 1.0, atol=NORMALIZATION_ATOL, rtol=0):
        raise ValueError("GLCM must be normalized to sum to one; counts are not accepted.")
    return p


def _describe(p: NDArray[np.float64]) -> NDArray[np.float64]:
    levels = np.arange(p.shape[0], dtype=np.float64)
    i, j = levels[:, None], levels[None, :]
    px, py = p.sum(axis=1), p.sum(axis=0)
    mu_x, mu_y = np.dot(levels, px), np.dot(levels, py)
    dx, dy = i - mu_x, j - mu_y
    var_x = np.sum(dx**2 * p)
    var_y = np.sum(dy**2 * p)
    difference_squared = (i - j)**2
    with np.errstate(divide="raise", invalid="raise", over="raise"):
        # Occupied support also identifies constant margins if the input sum
        # differs from one by accepted floating-point roundoff.
        constant = (np.count_nonzero(px) == 1 or np.count_nonzero(py) == 1
                    or var_x == 0.0 or var_y == 0.0)
        covariance = np.sum(dx * dy * p)
        # Separate square roots avoid underflow from multiplying tiny variances.
        corr = 0.0 if constant else covariance / np.sqrt(var_x) / np.sqrt(var_y)
        positive = p[p > 0]
        values = np.array([
            np.sum(p**2),
            np.sum(difference_squared * p),
            corr,
            var_x,
            np.sum(p / (1.0 + difference_squared)),
            -np.sum(positive * np.log2(positive)),
        ], dtype=np.float64)
    if not np.isfinite(values).all():
        raise ValueError("Descriptor computation produced non-finite values.")
    return values


def texture_features(matrix: ArrayLike) -> NDArray[np.float64]:
    """Return [ASM, contrast, correlation, row variance, IDM, entropy] for P."""
    return _describe(_probability_matrix(matrix))


def asm(matrix: ArrayLike) -> float:
    """Angular second moment: sum(P**2); energy would be sqrt(ASM)."""
    return float(texture_features(matrix)[0])


def contrast(matrix: ArrayLike) -> float:
    """Sum of (i-j)**2 * P(i,j)."""
    return float(texture_features(matrix)[1])


def correlation(matrix: ArrayLike) -> float:
    """Covariance divided by marginal standard deviations; constant margin -> 0."""
    return float(texture_features(matrix)[2])


def variance(matrix: ArrayLike) -> float:
    """Row-marginal variance: sum((i-mu_x)**2 * P(i,j))."""
    return float(texture_features(matrix)[3])


def idm(matrix: ArrayLike) -> float:
    """Inverse difference moment: sum(P(i,j)/(1+(i-j)**2))."""
    return float(texture_features(matrix)[4])


def entropy(matrix: ArrayLike) -> float:
    """Base-2 entropy; zero probabilities contribute zero without taking log(0)."""
    return float(texture_features(matrix)[5])


def feature_column_names() -> tuple[str, ...]:
    """C-order names: distance, angle, descriptor; e.g. asm_d1_a0 first."""
    degrees = tuple(int(round(np.degrees(angle))) for angle in ANGLES)
    return tuple(f"{name}_d{distance}_a{angle}"
                 for distance in DISTANCES for angle in degrees for name in FEATURE_NAMES)


FEATURE_COLUMNS = feature_column_names()


def extract_glcm_features(matrices: ArrayLike) -> NDArray[np.float64]:
    """Convert a normalized (16,16,3,4) GLCM stack into shape (3,4,6)."""
    p = _real_array(matrices)
    if p.shape != (LEVELS, LEVELS, len(DISTANCES), len(ANGLES)):
        raise ValueError("Expected GLCM shape (16, 16, 3, 4).")
    if not np.allclose(p.sum(axis=(0, 1)), 1.0, atol=NORMALIZATION_ATOL, rtol=0):
        raise ValueError("Every GLCM must be normalized to sum to one.")
    result = np.empty((len(DISTANCES), len(ANGLES), len(FEATURE_NAMES)), dtype=np.float64)
    for distance_index in range(len(DISTANCES)):
        for angle_index in range(len(ANGLES)):
            result[distance_index, angle_index] = _describe(p[:, :, distance_index, angle_index])
    return result


def flatten_glcm_features(matrices: ArrayLike) -> NDArray[np.float64]:
    """Return 72 values aligned exactly with FEATURE_COLUMNS, without pooling."""
    return extract_glcm_features(matrices).ravel(order="C")
