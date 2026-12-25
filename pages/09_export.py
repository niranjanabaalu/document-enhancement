# pages/09_export.py
"""Export page – download the result, the metrics and the processing log."""

import datetime as _dt

import pandas as pd
import streamlit as st

import ui_components as ui
from utils import image_utils, state

ui.brand_header("Export", "Download the result, the metrics and the processing log")
ui.stepper("Export")
ui.require_image("Export")

# ---------------------------------------------------------------------
# Choose the result to export
# ---------------------------------------------------------------------
_CANDIDATES = {
    "Cleaned": state.CLEANED,
    "Binary": state.BINARY,
    "Denoised": state.DENOISED,
    "Enhanced": state.ENHANCED,
    "Original": state.ORIGINAL,
}
available = [(name, key) for name, key in _CANDIDATES.items() if state.get(key) is not None]

labels = [name for name, _ in available]
choice = st.selectbox("Result to export", labels, key="export_choice")
result = state.get(dict(available)[choice])

col1, col2 = st.columns([2, 1])
with col1:
    with st.container(border=True):
        st.caption(f"Preview – {choice}")
        st.image(image_utils.convert_to_display(result), use_container_width=True)
with col2:
    info = image_utils.image_info(result)
    st.metric("Width", f"{info['width']} px")
    st.metric("Height", f"{info['height']} px")
    st.metric("Channels", info["channels"])
    st.caption(f"dtype: {info['dtype']}")

st.divider()

# ---------------------------------------------------------------------
# PNG download
# ---------------------------------------------------------------------
try:
    png_bytes = image_utils.encode_png(result)
except ValueError as exc:
    st.error(f"Could not encode the image: {exc}")
    png_bytes = None

name_stem = (state.get(state.SOURCE_NAME) or "document").rsplit(".", 1)[0]
if png_bytes is not None:
    if st.download_button(
        "Download PNG",
        data=png_bytes,
        file_name=f"{name_stem}_{choice.lower().replace(' ', '_')}.png",
        mime="image/png",
        icon=":material/download:",
        use_container_width=True,
    ):
        state.set_value(state.EXPORTED, True)

# ---------------------------------------------------------------------
# Metrics CSV
# ---------------------------------------------------------------------
metrics_data = state.get(state.METRICS)
if metrics_data:
    metrics_df = pd.DataFrame(
        {"Metric": list(metrics_data.keys()), "Value": [str(v) for v in metrics_data.values()]}
    )
    st.subheader("Metrics")
    st.dataframe(metrics_df, hide_index=True, use_container_width=True)
    st.download_button(
        "Download metrics CSV",
        data=metrics_df.to_csv(index=False).encode("utf-8"),
        file_name=f"{name_stem}_metrics.csv",
        mime="text/csv",
        icon=":material/table_view:",
        use_container_width=True,
    )
else:
    st.info("No metrics yet – run the Evaluation page to generate a metrics CSV.", icon=":material/analytics:")

# ---------------------------------------------------------------------
# Processing log CSV
# ---------------------------------------------------------------------
history = state.get(state.HISTORY) or []
if history:
    log_rows = []
    for record in history:
        params = record.get("params", {})
        log_rows.append(
            {
                "step": record.get("step", ""),
                "parameters": "; ".join(f"{k}={v}" for k, v in params.items()),
            }
        )
    log_df = pd.DataFrame(log_rows)
    st.subheader("Processing log")
    st.dataframe(log_df, hide_index=True, use_container_width=True)
    st.download_button(
        "Download processing log CSV",
        data=log_df.to_csv(index=False).encode("utf-8"),
        file_name=f"{name_stem}_pipeline_log.csv",
        mime="text/csv",
        icon=":material/receipt_long:",
        use_container_width=True,
    )
else:
    st.info("No processing steps recorded yet.", icon=":material/receipt_long:")

st.divider()
st.caption(
    f"Exported on {_dt.datetime.now().strftime('%Y-%m-%d %H:%M')} · "
    "Document Enhancement – Binarization & Enhancement of Historical/Degraded Documents."
)
