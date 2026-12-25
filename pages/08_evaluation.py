# pages/08_evaluation.py
"""Evaluation page – compare a result against an uploaded ground truth."""

import pandas as pd
import streamlit as st

import ui_components as ui
from utils import image_utils, metrics, state

ui.brand_header("Evaluation", "Measure PSNR, F-measure, pseudo-F-measure and DRD")
ui.stepper("Evaluate")
ui.require_image("Evaluate")

# ---------------------------------------------------------------------
# Which result to evaluate
# ---------------------------------------------------------------------
_CANDIDATES = {
    "Cleaned": state.CLEANED,
    "Binary": state.BINARY,
    "Denoised": state.DENOISED,
    "Enhanced": state.ENHANCED,
    "Original (grayscale)": state.ORIGINAL,
}
available = {name: key for name, key in _CANDIDATES.items() if state.get(key) is not None}

prediction, pred_name = ui.pick_source(
    state.CLEANED, state.BINARY, state.DENOISED, state.ENHANCED, state.ORIGINAL
)
prediction_label = next((n for n, k in _CANDIDATES.items() if state.get(k) is prediction), "Result")

# ---------------------------------------------------------------------
# Ground truth upload
# ---------------------------------------------------------------------
with st.expander("Ground truth", expanded=True):
    gt_file = st.file_uploader(
        "Upload a binary ground-truth mask (same document, ideally same size)",
        type=["jpg", "jpeg", "png", "bmp", "tif", "tiff"],
        key="gt_uploader",
    )
    if gt_file is not None:
        gt_id = f"{gt_file.name}:{gt_file.size}"
        if st.session_state.get("_gt_id") != gt_id:
            try:
                state.set_value(state.GROUND_TRUTH, image_utils.decode_image(gt_file.getvalue()))
                state.set_value(state.METRICS, None)
                st.session_state["_gt_id"] = gt_id
            except ValueError as exc:
                st.error(f"Could not read the ground truth: {exc}")
    if state.get(state.GROUND_TRUTH) is not None and st.button(
        "Clear ground truth", icon=":material/close:", key="gt_clear"
    ):
        state.set_value(state.GROUND_TRUTH, None)
        state.set_value(state.METRICS, None)
        st.session_state["_gt_id"] = None
        st.rerun()

gt = state.get(state.GROUND_TRUTH)

if gt is None:
    st.warning("Upload a ground-truth image to compute the metrics.", icon=":material/upload:")
    st.stop()

# ---------------------------------------------------------------------
# Prediction vs ground truth preview
# ---------------------------------------------------------------------
col1, col2 = st.columns(2)
with col1:
    with st.container(border=True):
        st.caption(f"Prediction – {prediction_label}")
        st.image(image_utils.convert_to_display(prediction), use_container_width=True)
with col2:
    with st.container(border=True):
        st.caption("Ground truth")
        st.image(image_utils.convert_to_display(gt), use_container_width=True)

# ---------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------
with st.spinner("Computing metrics…"):
    scores = metrics.evaluate_all(prediction, gt)

state.set_value(state.METRICS, {**scores, "prediction": prediction_label})
if state.get(state.HISTORY) is None or not any(
    h.get("step") == "Evaluation" for h in (state.get(state.HISTORY) or [])
):
    state.add_history("Evaluation", {"prediction": prediction_label})

st.subheader("Metrics")
m1, m2, m3, m4 = st.columns(4)
m1.metric("PSNR (dB)", "∞" if scores["psnr"] == float("inf") else f"{scores['psnr']:.2f}")
m2.metric("F-measure", f"{scores['f_measure']:.4f}")
m3.metric("pseudo-F-measure", f"{scores['pseudo_f_measure']:.4f}")
m4.metric("DRD", f"{scores['drd']:.4f}")

with st.expander("Full metric breakdown", expanded=True):
    table = pd.DataFrame(
        {
            "Metric": ["MSE", "PSNR (dB)", "Precision", "Recall", "F-measure", "pseudo-F-measure", "DRD"],
            "Value": [
                f"{scores['mse']:.4f}",
                "∞" if scores["psnr"] == float("inf") else f"{scores['psnr']:.4f}",
                f"{scores['precision']:.4f}",
                f"{scores['recall']:.4f}",
                f"{scores['f_measure']:.4f}",
                f"{scores['pseudo_f_measure']:.4f}",
                f"{scores['drd']:.4f}",
            ],
        }
    )
    st.dataframe(table, hide_index=True, use_container_width=True)

    counts = pd.DataFrame(
        {
            "Pixel class": ["True positive (ink)", "False positive", "False negative", "True negative"],
            "Count": [scores["tp"], scores["fp"], scores["fn"], scores["tn"]],
        }
    )
    st.dataframe(counts, hide_index=True, use_container_width=True)

with st.expander("How to read these metrics", expanded=False):
    st.markdown(
        """
- **PSNR** – pixel error in dB; higher is better. Only meaningful when prediction
  and ground truth are pixel-aligned.
- **Precision / Recall** – computed on the ink (dark) pixels.
- **F-measure** – harmonic mean of precision and recall (higher is better).
- **pseudo-F-measure** – F-measure whose recall term is measured against the
  *skeleton* of the ground truth, so it is more forgiving of stroke thickness.
- **DRD** – Distance-Reciprocal Distortion (Lu, Kot & Shi, 2004); lower is better.
  It weights flipped pixels by the reciprocal of their distance to the nearest
  disagreement, matching human perception more closely than PSNR.

**Limitations** – these are all pixel-level measures. They assume the ground
truth is aligned with the prediction and does not penalise structural noise that
a human would overlook. Use them as a guide, not as ground truth.
"""
    )

st.divider()
st.page_link("pages/09_export.py", label="Continue to Export", icon=":material/navigate_next:")
