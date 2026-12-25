# ui_components.py
"""Reusable Streamlit UI helpers shared by every page.

This module contains *presentation* code only – the image-processing logic lives
in the ``utils`` package.  Keeping the shared widgets here avoids duplicated
headings, guards and steppers across the ten pages.
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from utils import image_utils, state

# Ordered pipeline steps shown by the progress stepper.
PIPELINE_STEPS = ("Upload", "Enhance", "Denoise", "Binarize", "Clean", "Evaluate", "Export")

_CSS_PATH = Path(__file__).parent / "assets" / "style.css"


def inject_css() -> None:
    """Load ``assets/style.css`` exactly once per session."""
    if st.session_state.get("_css_loaded"):
        return
    try:
        css = _CSS_PATH.read_text(encoding="utf-8")
    except OSError:
        st.session_state["_css_loaded"] = True
        return
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    st.session_state["_css_loaded"] = True


def brand_header(title: str, subtitle: str = "") -> None:
    """Render the branded header band shown at the top of every page."""
    sub = f'<p class="de-subtitle">{subtitle}</p>' if subtitle else ""
    st.markdown(
        f'<div class="de-header"><h1>{title}</h1>{sub}</div>',
        unsafe_allow_html=True,
    )


def _completion_flags() -> dict:
    """Which pipeline steps already have a result in session state."""
    return {
        "Upload": state.get(state.ORIGINAL) is not None,
        "Enhance": state.get(state.ENHANCED) is not None,
        "Denoise": state.get(state.DENOISED) is not None,
        "Binarize": state.get(state.BINARY) is not None,
        "Clean": state.get(state.CLEANED) is not None,
        "Evaluate": state.get(state.METRICS) is not None,
        "Export": bool(state.get(state.EXPORTED)),
    }


def stepper(current: str) -> None:
    """Render the pipeline progress stepper (completed / current / pending)."""
    flags = _completion_flags()
    parts = []
    for step in PIPELINE_STEPS:
        if step == current:
            cls, mark = "de-step de-step-current", "&#9679;"
        elif flags.get(step):
            cls, mark = "de-step de-step-done", "&#10003;"
        else:
            cls, mark = "de-step de-step-todo", "&#9675;"
        parts.append(f'<span class="{cls}">{mark}&nbsp;{step}</span>')
    st.markdown(f'<div class="de-stepper">{"".join(parts)}</div>', unsafe_allow_html=True)


def require_image(step: str = "") -> None:
    """Guard: stop the page with a friendly message if no image is loaded."""
    if state.get(state.ORIGINAL) is None:
        if step:
            stepper(step)
        st.warning("No document loaded yet. Upload an image to begin the pipeline.")
        st.page_link("pages/02_upload.py", label="Go to Upload", icon=":material/upload:")
        st.stop()


def method_info(text: str) -> None:
    """Show a short explanatory tooltip/info box for the selected method."""
    st.info(text, icon=":material/lightbulb:")


def before_after(
    before,
    after,
    before_caption: str = "Before",
    after_caption: str = "After",
) -> None:
    """Show two images side by side inside bordered cards."""
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.caption(before_caption)
            st.image(image_utils.convert_to_display(before), use_container_width=True)
    with col2:
        with st.container(border=True):
            st.caption(after_caption)
            st.image(image_utils.convert_to_display(after), use_container_width=True)


def sidebar() -> None:
    """Render the shared sidebar: thumbnail, file info and a Reset button."""
    with st.sidebar:
        st.markdown('<p class="de-brand">Document Enhancement</p>', unsafe_allow_html=True)

        img = state.get(state.ORIGINAL)
        if img is None:
            st.caption("No image loaded.")
        else:
            st.image(image_utils.convert_to_display(img), use_container_width=True)
            info = image_utils.image_info(img)
            name = state.get(state.SOURCE_NAME) or "uploaded image"
            st.caption(f"**{name}**")
            st.caption(
                f"{info['width']} x {info['height']} px · {info['channels']} channel(s)"
            )
            st.caption(f"{info['size_bytes'] / 1024:.1f} KB")

        st.divider()
        if st.button("Reset all", icon=":material/restart_alt:", use_container_width=True):
            state.reset_all()
            st.rerun()


def pick_source(*keys: str):
    """Return the first non-``None`` array among ``keys`` (in order)."""
    for key in keys:
        value = state.get(key)
        if value is not None:
            return value, key
    return None, None


def processing_buttons(
    *,
    step_name: str,
    target_key: str,
    result,
    params: dict,
    next_page: str | None = None,
) -> None:
    """Render the shared Apply / Reset / Use-for-next-step button row.

    * **Apply**      – store ``result`` under ``target_key`` and log the step.
    * **Reset**      – clear ``target_key``.
    * **Use for next step** – store the result (if needed) and switch page.
    """
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button(
            "Apply",
            icon=":material/check_circle:",
            use_container_width=True,
            key=f"apply_{target_key}",
        ):
            state.set_value(target_key, result)
            state.add_history(step_name, params)
            st.success(f"{step_name}: result stored.")
    with col2:
        if st.button(
            "Reset",
            icon=":material/restart_alt:",
            use_container_width=True,
            key=f"reset_{target_key}",
        ):
            state.set_value(target_key, None)
            st.rerun()
    with col3:
        if next_page is not None:
            if st.button(
                "Use for next step",
                icon=":material/navigate_next:",
                use_container_width=True,
                key=f"next_{target_key}",
            ):
                state.set_value(target_key, result)
                state.add_history(step_name, params)
                st.switch_page(next_page)

