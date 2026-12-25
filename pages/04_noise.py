# pages/04_noise.py
"""Noise-removal page."""

import streamlit as st

import ui_components as ui
from utils import denoising, state

ui.brand_header("Noise", "Suppress scanner noise while keeping strokes sharp")
ui.stepper("Denoise")
ui.require_image("Denoise")

source, source_key = ui.pick_source(state.ENHANCED, state.GRAY, state.ORIGINAL)
st.caption(f"Working on the **{source_key}** image.")

_INFO = {
    "Gaussian Blur": "Averages the neighbourhood with a Gaussian kernel; fast but blurs edges.",
    "Median Filter": "Replaces each pixel with the median of its neighbourhood; excellent against salt-and-pepper noise.",
    "Bilateral Filter": "Smooths flat regions but preserves edges; `sigma_color` and `sigma_space` control the trade-off.",
    "Non-Local Means": "Averages similar patches across the whole image; slow but high quality. `h` sets the filter strength.",
}

left, right = st.columns([1, 2])
with left:
    with st.expander("Method & parameters", expanded=True):
        method = st.selectbox("Filter", list(denoising.DENOISING_METHODS), key="noise_method")
        params: dict = {}
        if method == "Gaussian Blur":
            params["ksize"] = st.slider("Kernel size (odd)", 1, 31, 5, 2, key="noise_gauss_k")
            params["sigma"] = st.slider("Sigma", 0.0, 10.0, 0.0, 0.5, key="noise_gauss_s")
        elif method == "Median Filter":
            params["ksize"] = st.slider("Kernel size (odd)", 1, 31, 3, 2, key="noise_median_k")
        elif method == "Bilateral Filter":
            params["d"] = st.slider("Neighbourhood diameter", 1, 25, 9, 1, key="noise_bil_d")
            params["sigma_color"] = st.slider("Sigma colour", 1.0, 200.0, 75.0, 1.0, key="noise_bil_c")
            params["sigma_space"] = st.slider("Sigma space", 1.0, 200.0, 75.0, 1.0, key="noise_bil_s")
        elif method == "Non-Local Means":
            params["h"] = st.slider("Filter strength (h)", 1.0, 30.0, 10.0, 1.0, key="noise_nlm_h")
            params["search_window"] = st.slider("Search window", 3, 35, 21, 2, key="noise_nlm_w")
        ui.method_info(_INFO[method])

with right:
    with st.spinner("Denoising…"):
        result = denoising.DENOISING_METHODS[method](source, **params)
    ui.before_after(source, result, "Before", f"After – {method}")

st.divider()
ui.processing_buttons(
    step_name=f"Denoise · {method}",
    target_key=state.DENOISED,
    result=result,
    params={"method": method, **params},
    next_page="pages/05_binarization.py",
)
