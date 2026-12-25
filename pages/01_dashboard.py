# pages/01_dashboard.py
"""Dashboard – overview of the project and quick links into the pipeline."""

import streamlit as st

import ui_components as ui

ui.brand_header(
    "Document Enhancement",
    "Binarization & enhancement of degraded and historical documents",
)
ui.stepper("")

st.markdown(
    "Welcome. This application implements a classical (non-deep-learning) "
    "image-processing pipeline for cleaning up scanned historical documents and "
    "converting them to clean black-and-white output."
)

st.subheader("Workflow")
st.markdown(
    "**Upload** → **Enhance** → **Denoise** → **Binarize** → **Clean** → "
    "**Evaluate** → **Export**"
)

col1, col2, col3 = st.columns(3)
with col1:
    with st.container(border=True):
        st.markdown("#### Start")
        st.page_link("pages/02_upload.py", label="Upload a document", icon=":material/upload_file:")
        st.caption("Load a JPG/PNG/TIFF/BMP scan or photograph.")
with col2:
    with st.container(border=True):
        st.markdown("#### Process")
        st.page_link("pages/03_enhancement.py", label="Enhancement", icon=":material/tune:")
        st.page_link("pages/04_noise.py", label="Noise removal", icon=":material/grain:")
        st.page_link("pages/05_binarization.py", label="Binarization", icon=":material/contrast:")
        st.page_link("pages/06_morphology.py", label="Morphology", icon=":material/grid_on:")
with col3:
    with st.container(border=True):
        st.markdown("#### Analyze & Output")
        st.page_link("pages/07_pipeline.py", label="Full pipeline", icon=":material/account_tree:")
        st.page_link("pages/08_evaluation.py", label="Evaluation", icon=":material/analytics:")
        st.page_link("pages/09_export.py", label="Export results", icon=":material/download:")

st.subheader("Available methods")
st.markdown(
    """
| Stage | Methods |
| --- | --- |
| Enhancement | Histogram equalization, CLAHE, Gamma correction, Brightness/contrast |
| Noise removal | Gaussian, Median, Bilateral, Non-Local Means |
| Binarization | Otsu, Global threshold, Adaptive mean, Adaptive Gaussian, Sauvola, Niblack |
| Morphology | Erosion, Dilation, Opening, Closing, Gradient, Top-hat, Black-hat, Speck removal |
| Metrics | PSNR, F-measure, Pseudo-F-measure, DRD, Precision/Recall |
"""
)

with st.expander("Limitations"):
    st.markdown(
        "- Methods are classical; heavily degraded documents may still require manual tuning.\n"
        "- Evaluation metrics require an optional ground-truth binary image; without it,\n"
        "  only the ground-truth-free pseudo-F-measure proxy can be computed.\n"
        "- DRD is sensitive to the definition of non-uniform blocks and is only meaningful\n"
        "  for binary document images."
    )
