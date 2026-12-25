# modules/preprocessing.py
"""Preprocessing module.
Provides functions for image upload, validation, optional resizing, intensity
normalization, and grayscale conversion. This implements Phase 2 functionality.
"""

import streamlit as st
import numpy as np
import cv2
from utils import image_utils, state

def run_page():
    # This page is the entry point for uploading an image, so no guard needed.
    st.header("Upload & Pre‑processing")
    st.subheader("Step 1: Upload image")
    uploaded = st.file_uploader(
        "Upload an image (JPG, JPEG, PNG, BMP, TIFF)",
        type=["jpg", "jpeg", "png", "bmp", "tif", "tiff"],
    )
    if uploaded is None:
        st.info("Please upload an image to begin.")
        return
    try:
        # Decode uploaded bytes to a NumPy array via OpenCV
        file_bytes = np.asarray(bytearray(uploaded.read()), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_UNCHANGED)
        if img is None:
            st.error("Failed to decode the image – it may be corrupted or an unsupported format.")
            return
    except Exception as e:
        st.error(f"Error reading the uploaded file: {e}")
        return

    # Store the original image (as read) in session state
    st.session_state[state.ORIGINAL] = img
    st.success("Image loaded successfully.")

    # -----------------------------------------------------------------
    # Basic image information
    # -----------------------------------------------------------------
    info = image_utils.image_info(img)
    st.write("**Image information**", info)
    st.image(image_utils.convert_to_display(img), caption="Original Image", use_column_width=True)

    # -----------------------------------------------------------------
    # Optional resizing – preserve aspect ratio
    # -----------------------------------------------------------------
    st.subheader("Step 2: Optional resizing (preserve aspect ratio)")
    max_dim = st.number_input(
        "Maximum dimension (pixels) – longest side (0 to skip)",
        min_value=0, max_value=5000, value=0, step=50,
        help="If non‑zero, the image will be resized so that the longer side equals this value.",
    )
    if max_dim > 0:
        try:
            img_resized = image_utils.resize_keep_aspect(img, max_dim)
            st.session_state[state.ORIGINAL] = img_resized
            st.image(image_utils.convert_to_display(img_resized), caption=f"Resized (max side = {max_dim}px)", use_column_width=True)
            st.success("Resizing applied.")
        except Exception as e:
            st.error(f"Resizing failed: {e}")

    # -----------------------------------------------------------------
    # Optional linear intensity normalization
    # -----------------------------------------------------------------
    st.subheader("Step 3: Intensity normalization (optional)")
    if st.checkbox("Apply linear intensity normalization (stretch to 0‑255)"):
        try:
            norm_img = image_utils.normalize_intensity(st.session_state[state.ORIGINAL])
            st.session_state[state.ORIGINAL] = norm_img
            st.image(image_utils.convert_to_display(norm_img), caption="Normalized Image", use_column_width=True)
            st.success("Normalization applied.")
        except Exception as e:
            st.error(f"Normalization failed: {e}")

    # -----------------------------------------------------------------
    # Grayscale conversion (user‑controlled)
    # -----------------------------------------------------------------
    st.subheader("Step 4: Grayscale conversion")
    if st.checkbox("Convert to grayscale now"):
        try:
            current = st.session_state[state.ORIGINAL]
            if current.ndim == 2:  # already grayscale
                gray = current.copy()
            else:
                gray = cv2.cvtColor(current, cv2.COLOR_BGR2GRAY)
            st.session_state[state.GRAY] = gray
            st.image(image_utils.convert_to_display(gray), caption="Grayscale Image", use_column_width=True)
            st.success("Grayscale conversion done.")
        except Exception as e:
            st.error(f"Grayscale conversion failed: {e}")
