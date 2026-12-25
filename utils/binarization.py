# utils/binarization.py
"""Binarization algorithms for degraded / historical documents.

Contract: NumPy array in → NumPy array out.  Every function returns a 2-D
``uint8`` image whose values are *only* 0 (ink / foreground) or 255
(background), so the result can be fed directly to the morphology and
evaluation steps.
"""

from __future__ import annotations

import cv2
import numpy as np

from utils import image_utils


def _gray(img: np.ndarray) -> np.ndarray:
    """Return a 2-D ``uint8`` grayscale copy of ``img``."""
    return image_utils.to_gray(img)


def _force_odd(k: int, minimum: int = 3) -> int:
    """Return an odd integer >= ``minimum`` (required by OpenCV block sizes)."""
    k = int(k)
    if k < minimum:
        k = minimum
    if k % 2 == 0:
        k += 1
    return k


def _clamp_block(block: int, shape: tuple[int, int]) -> int:
    """Make sure the adaptive block size fits inside a tiny image."""
    max_dim = min(shape[0], shape[1])
    block = _force_odd(block)
    if block >= max_dim:
        block = max_dim if max_dim % 2 == 1 else max_dim - 1
    if block < 3:
        block = 3
    return block


def _binarize_with_threshold(gray: np.ndarray, threshold: np.ndarray | float) -> np.ndarray:
    """Ink stays 0, background becomes 255 (per-pixel threshold)."""
    binary = np.where(gray > threshold, 255, 0)
    return binary.astype(np.uint8)


def global_threshold(img: np.ndarray, thresh: int = 127) -> np.ndarray:
    """Simple fixed global threshold (pixels <= thresh become ink)."""
    gray = _gray(img)
    _, binary = cv2.threshold(gray, int(thresh), 255, cv2.THRESH_BINARY)
    return binary


def otsu(img: np.ndarray) -> np.ndarray:
    """Otsu's automatic global threshold."""
    gray = _gray(img)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    return binary


def adaptive_mean(img: np.ndarray, block_size: int = 31, c: int = 10) -> np.ndarray:
    """Adaptive threshold: mean of the local neighbourhood minus ``c``."""
    gray = _gray(img)
    block = _clamp_block(block_size, gray.shape)
    return cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, block, int(c)
    )


def adaptive_gaussian(img: np.ndarray, block_size: int = 31, c: int = 10) -> np.ndarray:
    """Adaptive threshold using a Gaussian-weighted neighbourhood minus ``c``."""
    gray = _gray(img)
    block = _clamp_block(block_size, gray.shape)
    return cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, block, int(c)
    )


def _local_mean_std(gray_f: np.ndarray, window: int) -> tuple[np.ndarray, np.ndarray]:
    """Compute local mean and standard deviation with a box filter."""
    window = _force_odd(window)
    mean = cv2.boxFilter(gray_f, -1, (window, window), normalize=True, borderType=cv2.BORDER_REPLICATE)
    mean_sq = cv2.boxFilter(
        gray_f * gray_f, -1, (window, window), normalize=True, borderType=cv2.BORDER_REPLICATE
    )
    var = np.clip(mean_sq - mean * mean, 0, None)
    return mean, np.sqrt(var)


def sauvola(img: np.ndarray, window: int = 25, k: float = 0.2, r: float = 128.0) -> np.ndarray:
    """Sauvola local thresholding.

    Threshold ``T = m * (1 + k * (s / R - 1))`` where ``m`` and ``s`` are the
    local mean and standard deviation.  Well suited to documents with uneven
    illumination.
    """
    if r <= 0:
        raise ValueError("r must be positive.")
    gray = _gray(img).astype(np.float32)
    mean, std = _local_mean_std(gray, window)
    threshold = mean * (1.0 + float(k) * (std / float(r) - 1.0))
    return _binarize_with_threshold(gray, threshold)


def niblack(img: np.ndarray, window: int = 25, k: float = -0.2) -> np.ndarray:
    """Niblack local thresholding with ``T = m + k * s`` (``k`` usually < 0)."""
    gray = _gray(img).astype(np.float32)
    mean, std = _local_mean_std(gray, window)
    threshold = mean + float(k) * std
    return _binarize_with_threshold(gray, threshold)


# Registry used by the UI and the pipeline page.
BINARIZATION_METHODS = {
    "Otsu": otsu,
    "Global Threshold": global_threshold,
    "Adaptive Mean": adaptive_mean,
    "Adaptive Gaussian": adaptive_gaussian,
    "Sauvola": sauvola,
    "Niblack": niblack,
}
