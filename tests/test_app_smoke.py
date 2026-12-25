# tests/test_app_smoke.py
"""Smoke tests that load every page with *and* without an image.

Uses :class:`streamlit.testing.v1.AppTest` to run the application headlessly and
asserts that no exception is raised on any page.  Pages must be loaded through
``app.py`` because ``st.page_link`` / ``st.switch_page`` require the page
registry that ``st.navigation`` sets up.

The image is seeded directly into session state so the processing pages receive
a real NumPy array; the default (no-image) run exercises the page guards.
"""

import sys
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

APP = str(ROOT / "app.py")

PAGES = [
    "pages/01_dashboard.py",
    "pages/02_upload.py",
    "pages/03_enhancement.py",
    "pages/04_noise.py",
    "pages/05_binarization.py",
    "pages/06_morphology.py",
    "pages/07_pipeline.py",
    "pages/08_evaluation.py",
    "pages/09_export.py",
    "pages/10_about.py",
]


def _synthetic_seed() -> dict:
    """Build a fully-populated session state (colour, gray, binary, GT, log)."""
    rng = np.random.default_rng(0)
    colour = rng.integers(0, 256, size=(30, 40, 3), dtype=np.uint8)
    gray = rng.integers(0, 256, size=(30, 40), dtype=np.uint8)
    binary = np.where(gray < 128, 0, 255).astype(np.uint8)
    return {
        "original": colour,
        "gray": gray,
        "enhanced": gray,
        "denoised": gray,
        "binary": binary,
        "cleaned": binary,
        "ground_truth": binary,
        "history": [{"step": "Upload", "params": {"filename": "test.png"}}],
        "source_name": "test.png",
        "source_size": int(colour.nbytes),
        "metrics": None,
        "exported": False,
    }


def _load(page: str, seed: dict | None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60)
    if seed:
        for key, value in seed.items():
            at.session_state[key] = value
    at.run()
    at.switch_page(page)
    at.run()
    return at


def test_app_entry_has_no_image() -> None:
    """The app entry point (Dashboard) loads cleanly with an empty session."""
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    assert not at.exception, f"app.py raised: {at.exception}"


@pytest.mark.parametrize("page", PAGES)
def test_page_without_image(page: str) -> None:
    """Every page must load cleanly when no image has been uploaded."""
    at = _load(page, seed=None)
    assert not at.exception, f"{page} raised: {at.exception}"


@pytest.mark.parametrize("page", PAGES)
def test_page_with_image(page: str) -> None:
    """Every page must load cleanly when a full set of results is present."""
    at = _load(page, seed=_synthetic_seed())
    assert not at.exception, f"{page} raised: {at.exception}"
