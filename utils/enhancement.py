# utils/enhancement.py
"""Image enhancement algorithms.

Every public function follows the project contract: *a NumPy array goes in and
a NumPy array (``uint8``) comes out*.  Colour (BGR/BGRA) inputs are supported;
for the luminance-based methods (histogram equalization, CLAHE) the operation is
applied to the luminance channel so the result keeps the original number of
channels.
"""

from __future__ import annotations

import cv2
import numpy as np

from utils import image_utils


def _as_bgr_or_gray(img: np.ndarray) -> np.ndarray:
    """Normalise the input to a 2-D grayscale or 3-channel BGR ``uint8`` array."""
    img = image_utils.ensure_uint8(img)
    if img.ndim == 3 and img.shape[2] == 4:
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    return img


def histogram_equalization(img: np.ndarray) -> np.ndarray:
    """Global histogram equalization.

    Grayscale input is equalized directly.  Colour input is equalized on the
    luminance (Y) channel of the YCrCb colour space to avoid colour shifts.
    """
    img = _as_bgr_or_gray(img)
    if img.ndim == 2:
        return cv2.equalizeHist(img)
    ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    ycrcb[:, :, 0] = cv2.equalizeHist(ycrcb[:, :, 0])
    return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)


def clahe(img: np.ndarray, clip_limit: float = 2.0, tile_grid_size: int = 8) -> np.ndarray:
    """Contrast Limited Adaptive Histogram Equalization (per-tile).

    Parameters
    ----------
    clip_limit : float
        Threshold for contrast limiting (typical range 1.0-4.0).
    tile_grid_size : int
        Number of tiles per side used to split the image.
    """
    if clip_limit <= 0:
        raise ValueError("clip_limit must be positive.")
    if tile_grid_size < 1:
        raise ValueError("tile_grid_size must be >= 1.")
    img = _as_bgr_or_gray(img)
    clahe_obj = cv2.createCLAHE(
        clipLimit=float(clip_limit), tileGridSize=(int(tile_grid_size), int(tile_grid_size))
    )
    if img.ndim == 2:
        return clahe_obj.apply(img)
    ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    ycrcb[:, :, 0] = clahe_obj.apply(ycrcb[:, :, 0])
    return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)


def gamma_correction(img: np.ndarray, gamma: float = 1.0) -> np.ndarray:
    """Apply gamma correction ``s = 255 * (r / 255) ** (1 / gamma)``.

    ``gamma < 1`` brightens the image, ``gamma > 1`` darkens it.
    """
    if gamma <= 0:
        raise ValueError("gamma must be a positive number.")
    img = image_utils.ensure_uint8(img)
    inv_gamma = 1.0 / float(gamma)
    table = np.array(
        [((i / 255.0) ** inv_gamma) * 255 for i in range(256)], dtype="uint8"
    )
    return cv2.LUT(img, table)


def adjust_brightness_contrast(
    img: np.ndarray, brightness: int = 0, contrast: float = 1.0
) -> np.ndarray:
    """Linear brightness/contrast adjustment via ``convertScaleAbs``.

    ``contrast`` multiplies the pixel values (1.0 = unchanged) and
    ``brightness`` is added afterwards (range roughly -100..+100).
    """
    img = image_utils.ensure_uint8(img)
    return cv2.convertScaleAbs(img, alpha=float(contrast), beta=float(brightness))


# Registry used by the UI and the pipeline page: display name -> callable.
ENHANCEMENT_METHODS = {
    "Histogram Equalization": histogram_equalization,
    "CLAHE": clahe,
    "Gamma Correction": gamma_correction,
    "Brightness / Contrast": adjust_brightness_contrast,
}
