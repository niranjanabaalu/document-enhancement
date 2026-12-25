# utils/state.py
"""Central definition of Streamlit session-state keys for the project.

This is the *single* place where session-state key names are defined.  Every
page must import the constants from here instead of hard-coding string literals
so that the whole application stays consistent.

Canonical keys
--------------
original       - the raw uploaded image (NumPy array, BGR or grayscale)
gray           - grayscale version of the current working image
enhanced       - output of the enhancement step
denoised       - output of the noise-removal step
binary         - output of the binarization step
cleaned        - output of the morphological clean-up step
ground_truth   - optional reference binary mask used for evaluation
history        - list of ``{"step": str, "params": dict}`` records
"""

from __future__ import annotations

import copy
from typing import Any

import streamlit as st

# ---------------------------------------------------------------------
# Canonical key names
# ---------------------------------------------------------------------
ORIGINAL = "original"
GRAY = "gray"
ENHANCED = "enhanced"
DENOISED = "denoised"
BINARY = "binary"
CLEANED = "cleaned"
GROUND_TRUTH = "ground_truth"
HISTORY = "history"

# Non-image metadata (kept here so a single "Reset all" clears everything).
SOURCE_NAME = "source_name"
SOURCE_SIZE = "source_size"
METRICS = "metrics"
EXPORTED = "exported"

# Mapping of key -> default value.  ``HISTORY`` uses a *factory* (list) so that
# every reset gets a fresh, independent list object.
_DEFAULTS: dict[str, Any] = {
    ORIGINAL: None,
    GRAY: None,
    ENHANCED: None,
    DENOISED: None,
    BINARY: None,
    CLEANED: None,
    GROUND_TRUTH: None,
    HISTORY: [],
    SOURCE_NAME: None,
    SOURCE_SIZE: None,
    METRICS: None,
    EXPORTED: False,
}

# Keys that hold the linear image pipeline, in order.
PIPELINE_KEYS = (ORIGINAL, GRAY, ENHANCED, DENOISED, BINARY, CLEANED)


def _fresh_default(key: str) -> Any:
    """Return a new default value for ``key`` (deep-copied for mutables)."""
    return copy.deepcopy(_DEFAULTS[key])


def init_state() -> None:
    """Initialise every canonical key if it is missing from session state."""
    for key in _DEFAULTS:
        if key not in st.session_state:
            st.session_state[key] = _fresh_default(key)


def reset_all() -> None:
    """Reset every canonical key back to its default value."""
    for key in _DEFAULTS:
        st.session_state[key] = _fresh_default(key)


def get(key: str) -> Any:
    """Return the value stored under ``key`` (or ``None`` if unset)."""
    return st.session_state.get(key)


def set_value(key: str, value: Any) -> None:
    """Store ``value`` under ``key`` in session state."""
    st.session_state[key] = value


def has_image() -> bool:
    """True when an input image has been uploaded."""
    img = st.session_state.get(ORIGINAL)
    return img is not None


def add_history(step: str, params: dict | None = None) -> None:
    """Append a processing record to the pipeline history."""
    if HISTORY not in st.session_state or st.session_state[HISTORY] is None:
        st.session_state[HISTORY] = []
    st.session_state[HISTORY].append({"step": step, "params": dict(params or {})})


def clear_history() -> None:
    """Empty the pipeline history."""
    st.session_state[HISTORY] = []
