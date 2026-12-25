# app.py
"""Entry point for the *Binarization & Enhancement of Historical/Degraded
Documents* Streamlit application.

This file is intentionally thin: it configures the page, loads the shared CSS /
sidebar and registers the page navigation with ``st.navigation``.  All image
processing lives in the ``utils`` package and all UI lives in ``pages/``.
"""

import streamlit as st

import ui_components as ui
from utils import state

st.set_page_config(
    page_title="Document Enhancement",
    page_icon=":material/auto_stories:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialise the canonical session-state keys and inject the stylesheet once.
state.init_state()
ui.inject_css()

_PAGES = {
    "Start": [
        st.Page("pages/01_dashboard.py", title="Dashboard", icon=":material/dashboard:"),
        st.Page("pages/02_upload.py", title="Upload", icon=":material/upload_file:"),
    ],
    "Process": [
        st.Page("pages/03_enhancement.py", title="Enhancement", icon=":material/tune:"),
        st.Page("pages/04_noise.py", title="Noise", icon=":material/grain:"),
        st.Page("pages/05_binarization.py", title="Binarization", icon=":material/contrast:"),
        st.Page("pages/06_morphology.py", title="Morphology", icon=":material/grid_on:"),
    ],
    "Analyze": [
        st.Page("pages/07_pipeline.py", title="Pipeline", icon=":material/account_tree:"),
        st.Page("pages/08_evaluation.py", title="Evaluation", icon=":material/analytics:"),
    ],
    "Output": [
        st.Page("pages/09_export.py", title="Export", icon=":material/download:"),
        st.Page("pages/10_about.py", title="About", icon=":material/info:"),
    ],
}

navigation = st.navigation(_PAGES)

# Shared sidebar (thumbnail, file info, reset button) rendered below the menu.
ui.sidebar()

navigation.run()
