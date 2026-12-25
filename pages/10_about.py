# pages/10_about.py
"""About page – project description, methods and limitations."""

import streamlit as st

import ui_components as ui
from utils import binarization, denoising, enhancement, morphology

ui.brand_header("About", "Binarization & Enhancement of Historical/Degraded Documents")

st.markdown(
    """
This application is a hands-on toolkit for cleaning up **historical and
degraded documents**. The workflow is linear, and every stage reads the previous
stage's output:

`Upload → Enhance → Denoise → Binarize → Clean → Evaluate → Export`

Each processing page shows a **Before / After** comparison, explains the selected
method, and stores its result so the next step can pick it up automatically. No
image is ever overwritten – you can reset any step or the whole session at any
time from the sidebar.
"""
)

st.subheader("Available methods")

col1, col2 = st.columns(2)
with col1:
    st.markdown("**Enhancement**")
    for name in enhancement.ENHANCEMENT_METHODS:
        st.markdown(f"- {name}")
    st.markdown("**Noise removal**")
    for name in denoising.DENOISING_METHODS:
        st.markdown(f"- {name}")
with col2:
    st.markdown("**Binarization**")
    for name in binarization.BINARIZATION_METHODS:
        st.markdown(f"- {name}")
    st.markdown("**Morphology**")
    for name in morphology.MORPHOLOGY_METHODS:
        st.markdown(f"- {name}")

st.subheader("Evaluation metrics")
st.markdown(
    """
- **PSNR** – peak signal-to-noise ratio (dB, higher is better).
- **Precision / Recall / F-measure** – computed on the ink (dark) pixels.
- **pseudo-F-measure** – a skeleton-based F-measure that is more forgiving of
  stroke thickness.
- **DRD** – Distance-Reciprocal Distortion (Lu, Kot & Shi, *IEEE SPL*, 2004);
  lower is better, and it correlates better with human perception than PSNR.
"""
)

with st.expander("Limitations", expanded=True):
    st.markdown(
        """
- The metrics are **pixel-level** and assume the ground truth is aligned with
  the prediction. Unaligned scans can produce misleadingly low scores.
- Automatic methods (Otsu, Sauvola, Niblack, adaptive thresholding) perform well
  on common scans but may fail on very low-contrast or heavily stained
  documents; manual parameters can help.
- Enhancement and denoising are **not** lossless. Heavy denoising can erase thin
  strokes, so always inspect the Before / After view.
- DRD and pseudo-F-measure are only meaningful against a genuine ground-truth
  mask of the *same* document.
"""
    )

with st.expander("Architecture", expanded=False):
    st.markdown(
        """
- `app.py` – entry point: page config, CSS, `st.navigation`.
- `pages/` – one file per screen (upload, enhancement, denoising, binarization,
  morphology, pipeline, evaluation, export, about).
- `utils/` – the image-processing layer. Every function takes a NumPy array and
  returns a NumPy array, keeping logic separate from the UI.
- `ui_components.py` – shared presentation helpers (stepper, guards, buttons).
- `tests/` – pytest suite for the processing functions.
"""
    )

st.caption("Built with Streamlit · OpenCV · NumPy · scikit-image.")
