# utils/morphology.py
"""Morphological post-processing.

Contract: NumPy array in → NumPy array (``uint8``) out.  The classic operators
work on grayscale (colour inputs are converted first); the clean-up helpers
accept a binary image (ink = 0, background = 255) and always return a strictly
binary 0/255 result.
"""

from __future__ import annotations

import cv2
import numpy as np

from utils import image_utils


def _gray_or_uint8(img: np.ndarray) -> np.ndarray:
    """Return a 2-D ``uint8`` array (grayscale conversion if needed)."""
    if img.ndim == 2:
        return image_utils.ensure_uint8(img)
    return image_utils.to_gray(img)


def _kernel(ksize: int) -> np.ndarray:
    ksize = int(ksize)
    if ksize < 1:
        ksize = 1
    return cv2.getStructuringElement(cv2.MORPH_RECT, (ksize, ksize))


def erode(img: np.ndarray, ksize: int = 3, iterations: int = 1) -> np.ndarray:
    """Erosion (shrinks bright regions / thickens dark ink)."""
    return cv2.erode(_gray_or_uint8(img), _kernel(ksize), iterations=int(iterations))


def dilate(img: np.ndarray, ksize: int = 3, iterations: int = 1) -> np.ndarray:
    """Dilation (grows bright regions)."""
    return cv2.dilate(_gray_or_uint8(img), _kernel(ksize), iterations=int(iterations))


def opening(img: np.ndarray, ksize: int = 3) -> np.ndarray:
    """Opening = erosion followed by dilation (removes small bright specks)."""
    return cv2.morphologyEx(_gray_or_uint8(img), cv2.MORPH_OPEN, _kernel(ksize))


def closing(img: np.ndarray, ksize: int = 3) -> np.ndarray:
    """Closing = dilation followed by erosion (fills small dark holes)."""
    return cv2.morphologyEx(_gray_or_uint8(img), cv2.MORPH_CLOSE, _kernel(ksize))


def gradient(img: np.ndarray, ksize: int = 3) -> np.ndarray:
    """Morphological gradient (outline of the structures)."""
    return cv2.morphologyEx(_gray_or_uint8(img), cv2.MORPH_GRADIENT, _kernel(ksize))


def top_hat(img: np.ndarray, ksize: int = 9) -> np.ndarray:
    """Top-hat transform (bright structures smaller than the kernel)."""
    return cv2.morphologyEx(_gray_or_uint8(img), cv2.MORPH_TOPHAT, _kernel(ksize))


def black_hat(img: np.ndarray, ksize: int = 9) -> np.ndarray:
    """Black-hat transform (dark structures smaller than the kernel)."""
    return cv2.morphologyEx(_gray_or_uint8(img), cv2.MORPH_BLACKHAT, _kernel(ksize))


def _as_binary(img: np.ndarray) -> np.ndarray:
    """Return a 0/255 ``uint8`` forward image (ink = 255, background = 0)."""
    gray = _gray_or_uint8(img)
    return np.where(gray < 128, 255, 0).astype(np.uint8)


def remove_small_components(binary: np.ndarray, min_size: int = 20) -> np.ndarray:
    """Remove connected ink components smaller than ``min_size`` pixels.

    Operates on a binary image where ink = 0 / dark.  Returns a 0/255 image
    using the same convention (ink = 0).
    """
    if min_size < 0:
        raise ValueError("min_size must be >= 0.")
    forward = _as_binary(binary)  # ink = 255 here, easier for labelling
    num, labels, stats, _ = cv2.connectedComponentsWithStats(forward, connectivity=8)
    cleaned = np.zeros_like(forward)
    for label in range(1, num):  # 0 is the background label
        if stats[label, cv2.CC_STAT_AREA] >= int(min_size):
            cleaned[labels == label] = 255
    # Convert back to the project convention (ink = 0, background = 255)
    return np.where(cleaned > 0, 0, 255).astype(np.uint8)


def clean_binary(
    binary: np.ndarray, min_size: int = 20, fill_holes: bool = True, ksize: int = 1
) -> np.ndarray:
    """Convenience clean-up: optional opening, speck removal and hole filling."""
    result = _gray_or_uint8(binary)
    if ksize and int(ksize) > 1:
        # Opening on the forward (ink = 255) image removes small ink specks.
        result = 255 - opening(255 - result, ksize)
    if fill_holes:
        # Closing on the forward image fills pinholes in the strokes.
        result = 255 - closing(255 - result, 3)
    result = np.where(result > 127, 255, 0).astype(np.uint8)
    return remove_small_components(result, min_size=min_size)


# Registry used by the UI and the pipeline page.
MORPHOLOGY_METHODS = {
    "Erosion": erode,
    "Dilation": dilate,
    "Opening": opening,
    "Closing": closing,
    "Morphological Gradient": gradient,
    "Top-Hat": top_hat,
    "Black-Hat": black_hat,
}
