# utils/denoising.py
"""Noise-removal filters.

Contract: NumPy array in → NumPy array (``uint8``) out.  Gaussian, median and
bilateral filters operate on grayscale and colour images alike; Non-Local Means
uses the dedicated OpenCV routine for each case.
"""

from __future__ import annotations

import cv2
import numpy as np

from utils import image_utils


def _odd(k: int) -> int:
    """Force ``k`` to be a positive odd integer >= 1 (required by OpenCV)."""
    k = int(k)
    if k < 1:
        k = 1
    if k % 2 == 0:
        k += 1
    return k


def gaussian_blur(img: np.ndarray, ksize: int = 5, sigma: float = 0.0) -> np.ndarray:
    """Gaussian blur with an odd kernel size."""
    img = image_utils.ensure_uint8(img)
    kernel = _odd(ksize)
    return cv2.GaussianBlur(img, (kernel, kernel), float(sigma))


def median_blur(img: np.ndarray, ksize: int = 3) -> np.ndarray:
    """Median filter – very effective against salt-and-pepper noise."""
    img = image_utils.ensure_uint8(img)
    kernel = _odd(ksize)
    return cv2.medianBlur(img, kernel)


def bilateral_filter(
    img: np.ndarray, d: int = 9, sigma_color: float = 75.0, sigma_space: float = 75.0
) -> np.ndarray:
    """Edge-preserving bilateral filter."""
    img = image_utils.ensure_uint8(img)
    return cv2.bilateralFilter(img, int(d), float(sigma_color), float(sigma_space))


def non_local_means(img: np.ndarray, h: float = 10.0, search_window: int = 21) -> np.ndarray:
    """Non-Local Means denoising (grayscale and colour aware).

    ``h`` controls the filter strength; ``search_window`` is the size (in
    pixels) of the search window.
    """
    if h <= 0:
        raise ValueError("h must be positive.")
    img = image_utils.ensure_uint8(img)
    search_window = _odd(search_window)
    if img.ndim == 2:
        return cv2.fastNlMeansDenoising(img, None, float(h), 7, search_window)
    if img.shape[2] == 4:
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    return cv2.fastNlMeansDenoisingColored(img, None, float(h), float(h), 7, search_window)


# Registry used by the UI and the pipeline page.
DENOISING_METHODS = {
    "Gaussian Blur": gaussian_blur,
    "Median Filter": median_blur,
    "Bilateral Filter": bilateral_filter,
    "Non-Local Means": non_local_means,
}
