# pages/05_binarization.py
"""Binarization page – convert the document to ink / background."""

import streamlit as st

import ui_components as ui
from utils import binarization, state

ui.brand_header("Binarization", "Convert the document into clean black-and-white")
ui.stepper("Binarize")
ui.require_image("Binarize")

source, source_key = ui.pick_source(state.DENOISED, state.ENHANCED, state.GRAY, state.ORIGINAL)
st.caption(f"Working on the **{source_key}** image. Output uses ink = 0, background = 255.")

_INFO = {
    "Otsu": "Automatic global threshold that maximises between-class variance. Fast; struggles with uneven illumination.",
    "Global Threshold": "Fixed threshold. Simple baseline; sensitive to the chosen value.",
    "Adaptive Mean": "Per-pixel threshold = local mean − C. Handles illumination gradients.",
    "Adaptive Gaussian": "Like adaptive mean but with a Gaussian-weighted neighbourhood.",
    "Sauvola": "Local threshold using mean and standard deviation; a strong choice for degraded documents.",
    "Niblack": "Local threshold T = mean + k·std (k usually negative). Can amplify background noise.",
}

left, right = st.columns([1, 2])
with left:
    with st.expander("Method & parameters", expanded=True):
        method = st.selectbox("Binarization method", list(binarization.BINARIZATION_METHODS), key="bin_method")
        params: dict = {}
        if method == "Global Threshold":
            params["thresh"] = st.slider("Threshold", 0, 255, 127, 1, key="bin_thresh")
        elif method in ("Adaptive Mean", "Adaptive Gaussian"):
            params["block_size"] = st.slider("Block size (odd)", 3, 99, 31, 2, key="bin_block")
            params["c"] = st.slider("C (offset)", 0, 30, 10, 1, key="bin_c")
        elif method == "Sauvola":
            params["window"] = st.slider("Window size (odd)", 3, 99, 25, 2, key="bin_sau_w")
            params["k"] = st.slider("k", 0.0, 1.0, 0.2, 0.01, key="bin_sau_k")
        elif method == "Niblack":
            params["window"] = st.slider("Window size (odd)", 3, 99, 25, 2, key="bin_nib_w")
            params["k"] = st.slider("k", -1.0, 0.0, -0.2, 0.01, key="bin_nib_k")
        ui.method_info(_INFO[method])

with right:
    with st.spinner("Binarizing…"):
        result = binarization.BINARIZATION_METHODS[method](source, **params)
    ui.before_after(source, result, "Before (grayscale)", f"After – {method} (binary)")

st.divider()
ui.processing_buttons(
    step_name=f"Binarize · {method}",
    target_key=state.BINARY,
    result=result,
    params={"method": method, **params},
    next_page="pages/06_morphology.py",
)
