"""Read-only image loading and deterministic 8-bit grayscale quantization."""

from pathlib import Path
from typing import Literal

import cv2
import numpy as np
from numpy.typing import NDArray

LEVELS = 16


def _validate_uint8(image: NDArray[np.uint8]) -> None:
    if not isinstance(image, np.ndarray):
        raise TypeError("Expected a NumPy array.")
    if image.dtype != np.uint8:
        raise TypeError("Expected uint8 intensities in [0, 255]; no implicit rescaling is performed.")
    if image.size == 0:
        raise ValueError("Image must not be empty.")


def validate_grayscale(image: NDArray[np.uint8]) -> None:
    """Validate a nonempty 2-D uint8 image without copying or modifying it."""
    _validate_uint8(image)
    if image.ndim != 2:
        raise ValueError("Expected a 2-D grayscale image.")


def load_image(path: str | Path) -> NDArray[np.uint8]:
    """Decode into BGR uint8 using OpenCV; do not apply EXIF rotation.

    IMREAD_COLOR deliberately requests three channels and 8-bit decoding.
    Python reads the bytes to support Unicode paths on Windows; imdecode
    performs the actual OpenCV decoding without passing a path to its C API.
    Alpha is discarded and grayscale files become three-channel BGR images.
    The source file is never written, resized or recompressed.
    """
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(f"Image file does not exist: {source}")
    encoded = np.frombuffer(source.read_bytes(), dtype=np.uint8)
    if encoded.size == 0:
        raise ValueError(f"OpenCV could not decode empty image: {source}")
    try:
        image = cv2.imdecode(encoded, cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    except cv2.error as error:
        raise ValueError(f"OpenCV could not decode image: {source}") from error
    if image is None:
        raise ValueError(f"OpenCV could not decode image: {source}")
    _validate_uint8(image)
    if image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("Expected a three-channel BGR image after decoding.")
    return image


def to_grayscale(
    image: NDArray[np.uint8], *, color_order: Literal["BGR", "RGB"] = "BGR"
) -> NDArray[np.uint8]:
    """Convert explicit BGR/RGB data with cvtColor; copy grayscale inputs."""
    _validate_uint8(image)
    if color_order not in ("BGR", "RGB"):
        raise ValueError("color_order must be 'BGR' or 'RGB'.")
    if image.ndim == 2:
        return image.copy()
    if image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("Expected a 2-D grayscale or three-channel color image.")
    code = cv2.COLOR_BGR2GRAY if color_order == "BGR" else cv2.COLOR_RGB2GRAY
    return cv2.cvtColor(image, code)


def quantize_grayscale(image: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Map [0, 255] to [0, 15] by q = floor(I / 16), independent of image range."""
    validate_grayscale(image)
    return image // (256 // LEVELS)
