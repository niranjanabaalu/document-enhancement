# pages/02_upload.py
"""Upload page – the entry point of the pipeline."""

import streamlit as st

import ui_components as ui
from utils import image_utils, state

ui.brand_header("Upload", "Load a degraded / historical document to begin")
ui.stepper("Upload")

uploaded = st.file_uploader(
    "Upload an image (JPG, JPEG, PNG, BMP, TIFF)",
    type=["jpg", "jpeg", "png", "bmp", "tif", "tiff"],
)

if uploaded is None and state.get(state.ORIGINAL) is None:
    st.info("Please upload an image to begin.", icon=":material/upload:")
    st.stop()

if uploaded is not None:
    upload_id = f"{uploaded.name}:{uploaded.size}"
    if st.session_state.get("_upload_id") != upload_id:
        # A new file was uploaded – reset every downstream result.
        for key in (state.GRAY, state.ENHANCED, state.DENOISED, state.BINARY, state.CLEANED, state.METRICS):
            state.set_value(key, None)
        state.set_value(state.EXPORTED, False)
        state.clear_history()
        try:
            raw = image_utils.decode_image(uploaded.getvalue())
        except ValueError as exc:
            st.error(f"Could not read the image: {exc}")
            st.stop()
        st.session_state["_raw"] = raw
        state.set_value(state.ORIGINAL, raw)
        state.set_value(state.SOURCE_NAME, uploaded.name)
        state.set_value(state.SOURCE_SIZE, uploaded.size)
        state.add_history("Upload", {"filename": uploaded.name, "bytes": uploaded.size})
        st.session_state["_upload_id"] = upload_id

raw = st.session_state.get("_raw")
if raw is None:
    raw = state.get(state.ORIGINAL)

st.success("Image loaded successfully.", icon=":material/check_circle:")

working = raw

# ---------------------------------------------------------------------
# Optional resizing (preserves aspect ratio)
# ---------------------------------------------------------------------
with st.expander("Resize (optional)", expanded=False):
    st.caption("Reduce very large scans to speed up the processing steps.")
    max_dim = st.number_input(
        "Longest side in pixels (0 = keep original size)",
        min_value=0, max_value=8000, value=0, step=100,
    )
    if max_dim > 0:
        try:
            working = image_utils.resize_keep_aspect(working, int(max_dim))
            st.caption(f"Resized to {working.shape[1]} x {working.shape[0]} px.")
        except ValueError as exc:
            st.error(f"Resizing failed: {exc}")

# ---------------------------------------------------------------------
# Optional intensity normalization
# ---------------------------------------------------------------------
with st.expander("Intensity normalization (optional)", expanded=False):
    if st.checkbox("Stretch intensity range to 0-255"):
        working = image_utils.normalize_intensity(working)
        st.caption("Linear intensity stretch applied.")

state.set_value(state.ORIGINAL, working)

# ---------------------------------------------------------------------
# Grayscale conversion
# ---------------------------------------------------------------------
gray = None
with st.expander("Grayscale conversion", expanded=True):
    if st.checkbox("Convert to grayscale", value=True):
        gray = image_utils.to_gray(working)
        state.set_value(state.GRAY, gray)
    else:
        state.set_value(state.GRAY, None)

col1, col2 = st.columns(2)
with col1:
    with st.container(border=True):
        st.caption("Original")
        st.image(image_utils.convert_to_display(working), use_container_width=True)
with col2:
    with st.container(border=True):
        st.caption("Grayscale" if gray is not None else "Grayscale (not enabled)")
        if gray is not None:
            st.image(image_utils.convert_to_display(gray), use_container_width=True)
        else:
            st.caption("Enable the checkbox above to preview the grayscale image.")

info = image_utils.image_info(working)
st.markdown(
    f"""
**Image information**

| Property | Value |
| --- | --- |
| Filename | {state.get(state.SOURCE_NAME) or '—'} |
| Width x Height | {info['width']} x {info['height']} px |
| Channels | {info['channels']} |
| dtype | {info['dtype']} |
| Size | {info['size_bytes'] / 1024:.1f} KB |
"""
)

st.page_link("pages/03_enhancement.py", label="Continue to Enhancement", icon=":material/navigate_next:")
