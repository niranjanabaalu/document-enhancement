# pages/03_enhancement.py
"""Enhancement page – improve contrast / intensity of the document."""

import streamlit as st

import ui_components as ui
from utils import enhancement, state

ui.brand_header("Enhancement", "Improve contrast and legibility of the scan")
ui.stepper("Enhance")
ui.require_image("Enhance")

source, source_key = ui.pick_source(state.GRAY, state.ORIGINAL)
st.caption(f"Working on the **{source_key}** image.")

_INFO = {
    "Histogram Equalization": "Redistributes intensities so the histogram spans the full range. Applied to luminance on colour images.",
    "CLAHE": "Contrast-Limited Adaptive Histogram Equalization. `clip_limit` limits contrast amplification; the tile grid splits the image into local regions.",
    "Gamma Correction": "Non-linear mapping. gamma < 1 brightens faint strokes; gamma > 1 darkens and increases contrast.",
    "Brightness / Contrast": "Linear adjustment: contrast multiplies the pixel values, brightness adds an offset.",
}

left, right = st.columns([1, 2])
with left:
    with st.expander("Method & parameters", expanded=True):
        method = st.selectbox(
            "Enhancement method", list(enhancement.ENHANCEMENT_METHODS), key="enh_method"
        )
        params: dict = {}
        if method == "CLAHE":
            params["clip_limit"] = st.slider("Clip limit", 0.5, 10.0, 2.0, 0.1, key="enh_clip")
            params["tile_grid_size"] = st.slider("Tile grid size", 2, 32, 8, 1, key="enh_tile")
        elif method == "Gamma Correction":
            params["gamma"] = st.slider("Gamma", 0.1, 5.0, 1.0, 0.05, key="enh_gamma")
        elif method == "Brightness / Contrast":
            params["brightness"] = st.slider("Brightness offset", -100, 100, 0, 1, key="enh_bright")
            params["contrast"] = st.slider("Contrast factor", 0.1, 3.0, 1.0, 0.05, key="enh_contrast")
        ui.method_info(_INFO[method])

with right:
    with st.spinner("Enhancing…"):
        result = enhancement.ENHANCEMENT_METHODS[method](source, **params)
    ui.before_after(source, result, "Before", f"After – {method}")

st.divider()
ui.processing_buttons(
    step_name=f"Enhance · {method}",
    target_key=state.ENHANCED,
    result=result,
    params={"method": method, **params},
    next_page="pages/04_noise.py",
)
