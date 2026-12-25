# modules/enhancement.py
"""Image Enhancement module – Phase 2 implementation.

Provides four classic enhancement techniques:

1. **Histogram Equalization** – global contrast stretch for grayscale images.
2. **CLAHE** – Contrast Limited Adaptive Histogram Equalization (per‑tile).
3. **Gamma Correction** – non‑linear intensity mapping.
4. **Brightness / Contrast Adjustment** – interactive linear scaling.

Each algorithm is encapsulated in its own function and the Streamlit UI
(`run_page`) lets the user select a method, tweak parameters and view the
result side‑by‑side with the original image.
"""

import streamlit as st
import cv2
import numpy as np
from utils import image_utils, state

# ---------------------------------------------------------------------
# Helper functions – each returns a uint8 image ready for display.
# ---------------------------------------------------------------------

def _histogram_equalization(gray: np.ndarray) -> np.ndarray:
    """Apply global histogram equalization to a grayscale image.
    OpenCV's ``equalizeHist`` expects a single‑channel 8‑bit image.
    """
    if gray.ndim != 2:
        raise ValueError("Histogram equalization requires a grayscale image.")
    return cv2.equalizeHist(gray)


def _clahe(gray: np.ndarray, clip_limit: float = 2.0, tile_grid_size: int = 8) -> np.ndarray:
    """CLAHE implementation.

    Parameters
    ----------
    gray : np.ndarray
        Grayscale input.
    clip_limit : float
        Threshold for contrast limiting. Typical values: 1.0‑4.0.
    tile_grid_size : int
        Number of tiles in each dimension (the image is split into a grid).
    """
    if gray.ndim != 2:
        raise ValueError("CLAHE requires a grayscale image.")
    clahe_obj = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_grid_size, tile_grid_size))
    return clahe_obj.apply(gray)


def _gamma_correction(img: np.ndarray, gamma: float = 1.0) -> np.ndarray:
    """Apply gamma correction.

    s = c * r^γ  (c is 1 for 8‑bit images).  Input and output are ``uint8``.
    """
    if gamma <= 0:
        raise ValueError("Gamma must be a positive number.")
    inv_gamma = 1.0 / gamma
    # Build a lookup table mapping the pixel values [0,255] -> corrected values
    table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in range(256)], dtype="uint8")
    return cv2.LUT(img, table)


def _adjust_brightness_contrast(img: np.ndarray, brightness: int = 0, contrast: float = 1.0) -> np.ndarray:
    """Adjust brightness and contrast using ``convertScaleAbs``.

    * ``brightness`` is added to pixel values (range roughly -100…+100).
    * ``contrast`` is a multiplier (1.0 = no change, >1 increases contrast).
    """
    # ``alpha`` = contrast, ``beta`` = brightness
    adjusted = cv2.convertScaleAbs(img, alpha=contrast, beta=brightness)
    return adjusted

# ---------------------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------------------

def run_page():
    st.header("Image Enhancement")

    # Require that an image (original or grayscale) is already loaded.
    if st.session_state.get(state.ORIGINAL) is None:
        st.warning("Please upload an image in the *Document Upload* page first.")
        return

    # Determine which image to work on – prefer grayscale if present.
    # NOTE: never use ``a or b`` on NumPy arrays – the truth value is
    # ambiguous.  Always compare explicitly with ``is None``.
    gray_img = st.session_state.get(state.GRAY)
    base_img = gray_img if gray_img is not None else st.session_state[state.ORIGINAL]
    st.subheader("Base image used for enhancement")
    st.image(image_utils.convert_to_display(base_img), caption="Base Image", use_column_width=True)

    # -----------------------------------------------------------------
    # Choose algorithm
    # -----------------------------------------------------------------
    method = st.selectbox(
        "Select enhancement method",
        [
            "Histogram Equalization (grayscale only)",
            "CLAHE (grayscale only)",
            "Gamma Correction",
            "Brightness / Contrast Adjustment",
        ],
    )

    result_img = None
    params_info = ""

    if method == "Histogram Equalization (grayscale only)":
        if base_img.ndim != 2:
            st.error("Histogram Equalization works only on a grayscale image. Enable the grayscale conversion first.")
            return
        result_img = _histogram_equalization(base_img)
        params_info = "Global contrast stretch applied."

    elif method == "CLAHE (grayscale only)":
        if base_img.ndim != 2:
            st.error("CLAHE works only on a grayscale image. Enable the grayscale conversion first.")
            return
        clip = st.slider("Clip limit", min_value=0.5, max_value=10.0, value=2.0, step=0.1)
        tile = st.slider("Tile grid size (tiles per side)", min_value=2, max_value=64, value=8, step=1)
        result_img = _clahe(base_img, clip_limit=clip, tile_grid_size=tile)
        params_info = f"Clip limit={clip}, tile grid={tile}x{tile}."

    elif method == "Gamma Correction":
        gamma = st.slider("Gamma value", min_value=0.1, max_value=5.0, value=1.0, step=0.05)
        result_img = _gamma_correction(base_img, gamma=gamma)
        params_info = f"Gamma={gamma:.2f}. Values <1 brighten; >1 darken the image."

    elif method == "Brightness / Contrast Adjustment":
        brightness = st.slider("Brightness offset", min_value=-100, max_value=100, value=0, step=1)
        contrast = st.slider("Contrast factor", min_value=0.1, max_value=3.0, value=1.0, step=0.05)
        result_img = _adjust_brightness_contrast(base_img, brightness=brightness, contrast=contrast)
        params_info = f"Brightness={brightness}, Contrast={contrast:.2f}."

    # -----------------------------------------------------------------
    # Show result and store in session state
    # -----------------------------------------------------------------
    if result_img is not None:
        st.session_state[state.ENHANCED] = result_img
        st.subheader("Enhanced image")
        st.image(image_utils.convert_to_display(result_img), caption="Enhanced Result", use_column_width=True)
        st.write(params_info)
        st.success("Enhancement completed and stored in session state.")

    # -----------------------------------------------------------------
    # Display histograms for methods where it is meaningful (Histogram
    # Equalization and CLAHE).  For other methods we simply show the image.
    # -----------------------------------------------------------------
    if method in ["Histogram Equalization (grayscale only)", "CLAHE (grayscale only)"]:
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(8, 3))
        # Original histogram
        ax[0].hist(base_img.ravel(), bins=256, range=(0, 255), color="gray")
        ax[0].set_title("Original Histogram")
        # Result histogram
        ax[1].hist(result_img.ravel(), bins=256, range=(0, 255), color="gray")
        ax[1].set_title("Result Histogram")
        st.pyplot(fig)
