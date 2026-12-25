# utils/image_utils.py
"""Utility functions for image handling used across the project.

Only minimal helpers required for Phase 2 are provided:

* ``convert_to_display`` – already present, converts BGR/gray to RGB for
  ``st.image``.
* ``resize_keep_aspect`` – resize an image so that the longer side does not
  exceed ``max_dim`` while preserving the original aspect ratio.
* ``normalize_intensity`` – linearly stretch pixel values to the full 0‑255
  range (useful for faint historical documents).  The function works for both
  grayscale (2‑D) and color (3‑D) images.

All functions return ``np.ndarray`` of type ``uint8`` ready for further
processing.
"""

import cv2
import numpy as np
from typing import Tuple

def convert_to_display(img: np.ndarray) -> np.ndarray:
    """Convert an OpenCV image (BGR, BGRA or grayscale) to an RGB ``uint8`` array.
    Streamlit's ``st.image`` expects RGB ordering.
    """
    if img.ndim == 2:  # Grayscale – replicate channels to RGB
        rgb = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
    elif img.shape[2] == 3:
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    elif img.shape[2] == 4:
        # Drop the alpha channel, then treat as BGR
        rgb = cv2.cvtColor(img, cv2.COLOR_BGRA2RGB)
    else:
        # Unexpected number of channels – fall back to raw data (ensure uint8)
        rgb = img
    return rgb.astype(np.uint8)

def resize_keep_aspect(img: np.ndarray, max_dim: int) -> np.ndarray:
    """Resize ``img`` so that its longest side equals ``max_dim``.

    Parameters
    ----------
    img : np.ndarray
        Input image (grayscale or BGR).
    max_dim : int
        Maximum length of the longer side after resizing. Must be > 0.

    Returns
    -------
    np.ndarray
        Resized image with the same number of channels as the input.
    """
    if max_dim <= 0:
        raise ValueError("max_dim must be a positive integer")

    h, w = img.shape[:2]
    # If image already fits, return a copy to keep semantics consistent
    if max(h, w) <= max_dim:
        return img.copy()

    # Compute scale factor preserving aspect ratio
    scale = max_dim / float(max(h, w))
    new_w = int(round(w * scale))
    new_h = int(round(h * scale))
    resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    return resized

def normalize_intensity(img: np.ndarray) -> np.ndarray:
    """Linearly stretch the intensity range of ``img`` to ``0‑255``.

    Supports both 2‑D grayscale and 3‑D BGR images.  The operation is performed
    channel‑wise for color images.
    """
    if img.dtype != np.uint8:
        # Convert to float for accurate min/max computation
        img_float = img.astype(np.float32)
    else:
        img_float = img.astype(np.float32)

    # Compute per‑channel minima and maxima
    if img_float.ndim == 2:
        min_val = img_float.min()
        max_val = img_float.max()
        if max_val == min_val:
            # Image is flat; return a zero array
            norm = np.zeros_like(img_float, dtype=np.uint8)
        else:
            norm = 255 * (img_float - min_val) / (max_val - min_val)
    else:
        # Color image – operate on each channel independently
        channels = cv2.split(img_float)
        norm_channels = []
        for c in channels:
            min_val = c.min()
            max_val = c.max()
            if max_val == min_val:
                norm_c = np.zeros_like(c)
            else:
                norm_c = 255 * (c - min_val) / (max_val - min_val)
            norm_channels.append(norm_c)
        norm = cv2.merge(norm_channels)

    return norm.astype(np.uint8)

def image_info(img: np.ndarray) -> dict:
    """Return a dictionary with basic image metadata.

    Keys: ``height``, ``width``, ``channels``, ``dtype`` and ``size_bytes``.
    """
    h, w = img.shape[:2]
    channels = 1 if img.ndim == 2 else img.shape[2]
    return {
        "height": h,
        "width": w,
        "channels": channels,
        "dtype": str(img.dtype),
        "size_bytes": img.nbytes,
    }


# ---------------------------------------------------------------------
# Additional helpers used by the processing pipeline (array in → array out)
# ---------------------------------------------------------------------

def decode_image(data: bytes, flags: int = cv2.IMREAD_COLOR) -> np.ndarray:
    """Decode raw image ``bytes`` into a NumPy array using OpenCV.

    Raises
    ------
    ValueError
        If the bytes cannot be decoded as an image.
    """
    buffer = np.frombuffer(data, dtype=np.uint8)
    img = cv2.imdecode(buffer, flags)
    if img is None:
        raise ValueError("Could not decode image data (unsupported or corrupted).")
    return img


def encode_png(img: np.ndarray) -> bytes:
    """Encode a NumPy image to PNG ``bytes`` (for download buttons)."""
    ok, buffer = cv2.imencode(".png", img)
    if not ok:
        raise ValueError("PNG encoding failed.")
    return buffer.tobytes()


def to_gray(img: np.ndarray) -> np.ndarray:
    """Return a 2-D ``uint8`` grayscale version of ``img``.

    Handles grayscale, BGR and BGRA inputs.  A copy is always returned so the
    caller can safely modify the result.
    """
    if img.ndim == 2:
        return img.astype(np.uint8, copy=True)
    if img.shape[2] == 4:
        return cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)
    if img.shape[2] == 3:
        return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Fallback: take the first channel
    return img[:, :, 0].astype(np.uint8, copy=True)


def ensure_uint8(img: np.ndarray) -> np.ndarray:
    """Clip and convert ``img`` to ``uint8`` (values outside 0-255 clamped)."""
    if img.dtype == np.uint8:
        return img
    return np.clip(img, 0, 255).astype(np.uint8)

