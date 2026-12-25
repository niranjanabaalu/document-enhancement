# pages/06_morphology.py
"""Morphological clean-up page."""

import streamlit as st

import ui_components as ui
from utils import morphology, state

ui.brand_header("Morphology", "Clean the binary image and remove small specks")
ui.stepper("Clean")
ui.require_image("Clean")

source, source_key = ui.pick_source(state.BINARY, state.DENOISED, state.ENHANCED, state.GRAY, state.ORIGINAL)
st.caption(f"Working on the **{source_key}** image.")

_INFO = {
    "Erosion": "Shrinks bright regions; with ink = 0 this thickens the ink.",
    "Dilation": "Grows bright regions; with ink = 0 this thins the ink.",
    "Opening": "Erosion then dilation – removes small bright specks.",
    "Closing": "Dilation then erosion – fills small dark holes in the strokes.",
    "Morphological Gradient": "Difference between dilation and erosion – outlines the structures.",
    "Top-Hat": "Bright structures smaller than the kernel.",
    "Black-Hat": "Dark structures smaller than the kernel.",
    "Speck removal": "Removes connected ink components smaller than the given area (noise specks).",
}

_METHODS = list(morphology.MORPHOLOGY_METHODS) + ["Speck removal"]

left, right = st.columns([1, 2])
with left:
    with st.expander("Operation & parameters", expanded=True):
        method = st.selectbox("Operation", _METHODS, key="morph_method")
        params: dict = {}
        if method == "Speck removal":
            params["min_size"] = st.slider("Minimum component area (px)", 1, 200, 20, 1, key="morph_min_area")
            params["fill_holes"] = st.checkbox("Fill small holes (closing)", value=True, key="morph_fill")
        else:
            ksize = st.slider("Kernel size (odd)", 1, 31, 3, 2, key="morph_k")
            if method in ("Erosion", "Dilation"):
                params["ksize"] = ksize
                params["iterations"] = st.slider("Iterations", 1, 5, 1, 1, key="morph_iter")
            else:
                params["ksize"] = ksize
        ui.method_info(_INFO[method])

with right:
    with st.spinner("Applying morphology…"):
        if method == "Speck removal":
            result = morphology.clean_binary(
                source, min_size=params["min_size"], fill_holes=params["fill_holes"]
            )
        else:
            result = morphology.MORPHOLOGY_METHODS[method](source, **params)
    ui.before_after(source, result, "Before", f"After – {method}")

st.divider()
ui.processing_buttons(
    step_name=f"Morphology · {method}",
    target_key=state.CLEANED,
    result=result,
    params={"method": method, **params},
    next_page="pages/08_evaluation.py",
)
