# pages/07_pipeline.py
"""Pipeline page – run the whole chain and compare binarization methods."""

import numpy as np
import streamlit as st

import ui_components as ui
from utils import binarization, denoising, enhancement, image_utils, morphology, state

ui.brand_header("Pipeline", "Run the full chain and compare binarization methods")
ui.stepper("")
ui.require_image("")


# ---------------------------------------------------------------------
# Cached wrappers for the heavy operations
# ---------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def cached_enhance(img: np.ndarray, method: str, params_items: tuple) -> np.ndarray:
    return enhancement.ENHANCEMENT_METHODS[method](img, **dict(params_items))


@st.cache_data(show_spinner=False)
def cached_denoise(img: np.ndarray, method: str, params_items: tuple) -> np.ndarray:
    return denoising.DENOISING_METHODS[method](img, **dict(params_items))


@st.cache_data(show_spinner=False)
def cached_binarize(img: np.ndarray, method: str, params_items: tuple) -> np.ndarray:
    return binarization.BINARIZATION_METHODS[method](img, **dict(params_items))


# ---------------------------------------------------------------------
# Controls
# ---------------------------------------------------------------------
with st.expander("Configure the pipeline", expanded=True):
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**1 · Enhancement**")
        enh_method = st.selectbox("Method", list(enhancement.ENHANCEMENT_METHODS), key="pipe_enh")
        enh_params: dict = {}
        if enh_method == "CLAHE":
            enh_params["clip_limit"] = st.slider("Clip limit", 0.5, 10.0, 2.0, 0.1, key="pipe_enh_clip")
            enh_params["tile_grid_size"] = st.slider("Tile grid", 2, 32, 8, 1, key="pipe_enh_tile")
        elif enh_method == "Gamma Correction":
            enh_params["gamma"] = st.slider("Gamma", 0.1, 5.0, 1.0, 0.05, key="pipe_enh_gamma")
        elif enh_method == "Brightness / Contrast":
            enh_params["brightness"] = st.slider("Brightness", -100, 100, 0, 1, key="pipe_enh_b")
            enh_params["contrast"] = st.slider("Contrast", 0.1, 3.0, 1.0, 0.05, key="pipe_enh_c")

    with col2:
        st.markdown("**2 · Noise removal**")
        den_method = st.selectbox("Filter", list(denoising.DENOISING_METHODS), key="pipe_den")
        den_params: dict = {}
        if den_method == "Gaussian Blur":
            den_params["ksize"] = st.slider("Kernel size", 1, 31, 5, 2, key="pipe_den_gk")
            den_params["sigma"] = st.slider("Sigma", 0.0, 10.0, 0.0, 0.5, key="pipe_den_gs")
        elif den_method == "Median Filter":
            den_params["ksize"] = st.slider("Kernel size", 1, 31, 3, 2, key="pipe_den_mk")
        elif den_method == "Bilateral Filter":
            den_params["d"] = st.slider("Diameter", 1, 25, 9, 1, key="pipe_den_bd")
            den_params["sigma_color"] = st.slider("Sigma colour", 1.0, 200.0, 75.0, 1.0, key="pipe_den_bc")
            den_params["sigma_space"] = st.slider("Sigma space", 1.0, 200.0, 75.0, 1.0, key="pipe_den_bs")
        elif den_method == "Non-Local Means":
            den_params["h"] = st.slider("Strength h", 1.0, 30.0, 10.0, 1.0, key="pipe_den_h")
            den_params["search_window"] = st.slider("Search window", 3, 35, 21, 2, key="pipe_den_w")

    with col3:
        st.markdown("**3 · Binarization**")
        bin_method = st.selectbox("Method", list(binarization.BINARIZATION_METHODS), key="pipe_bin")
        bin_params: dict = {}
        if bin_method == "Global Threshold":
            bin_params["thresh"] = st.slider("Threshold", 0, 255, 127, 1, key="pipe_bin_t")
        elif bin_method in ("Adaptive Mean", "Adaptive Gaussian"):
            bin_params["block_size"] = st.slider("Block size", 3, 99, 31, 2, key="pipe_bin_bs")
            bin_params["c"] = st.slider("C", 0, 30, 10, 1, key="pipe_bin_c")
        elif bin_method == "Sauvola":
            bin_params["window"] = st.slider("Window", 3, 99, 25, 2, key="pipe_bin_sw")
            bin_params["k"] = st.slider("k", 0.0, 1.0, 0.2, 0.01, key="pipe_bin_sk")
        elif bin_method == "Niblack":
            bin_params["window"] = st.slider("Window", 3, 99, 25, 2, key="pipe_bin_nw")
            bin_params["k"] = st.slider("k", -1.0, 0.0, -0.2, 0.01, key="pipe_bin_nk")

    st.markdown("**4 · Clean-up**")
    clean_min_size = st.slider("Remove components smaller than (px)", 0, 200, 20, 1, key="pipe_clean")

run = st.button("Run full pipeline", icon=":material/play_arrow:", type="primary")

source, _ = ui.pick_source(state.GRAY, state.ORIGINAL)

if run:
    with st.spinner("Running the full pipeline…"):
        enhanced = cached_enhance(source, enh_method, tuple(enh_params.items()))
        denoised = cached_denoise(enhanced, den_method, tuple(den_params.items()))
        binary = cached_binarize(denoised, bin_method, tuple(bin_params.items()))
        cleaned = morphology.clean_binary(binary, min_size=clean_min_size, fill_holes=True)

        state.set_value(state.ENHANCED, enhanced)
        state.set_value(state.DENOISED, denoised)
        state.set_value(state.BINARY, binary)
        state.set_value(state.CLEANED, cleaned)
        state.clear_history()
        state.add_history("Pipeline · Enhance", {"method": enh_method, **enh_params})
        state.add_history("Pipeline · Denoise", {"method": den_method, **den_params})
        state.add_history("Pipeline · Binarize", {"method": bin_method, **bin_params})
        state.add_history("Pipeline · Clean", {"min_size": clean_min_size})
    st.success("Pipeline finished – results stored in session state.", icon=":material/check_circle:")

stages = [
    ("Original (grayscale)", source),
    ("Enhanced", state.get(state.ENHANCED)),
    ("Denoised", state.get(state.DENOISED)),
    ("Binarized", state.get(state.BINARY)),
    ("Cleaned", state.get(state.CLEANED)),
]
stages = [(name, img) for name, img in stages if img is not None]
if stages:
    st.subheader("Pipeline result")
    cols = st.columns(len(stages))
    for col, (name, img) in zip(cols, stages):
        with col:
            with st.container(border=True):
                st.caption(name)
                st.image(image_utils.convert_to_display(img), use_container_width=True)

st.divider()
st.subheader("Compare all binarization methods")
st.caption("Every method is applied to the same binarization input (the denoised image, or the pipeline source).")

compare_source = state.get(state.DENOISED)
if compare_source is None:
    compare_source = source

methods = list(binarization.BINARIZATION_METHODS)
with st.spinner("Computing all binarization methods…"):
    results = {m: cached_binarize(compare_source, m, tuple()) for m in methods}

grid = st.columns(3)
for idx, method in enumerate(methods):
    with grid[idx % 3]:
        with st.container(border=True):
            st.caption(method)
            st.image(image_utils.convert_to_display(results[method]), use_container_width=True)
