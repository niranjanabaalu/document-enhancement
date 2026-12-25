# tests/test_enhancement.py
"""Tests for utils.enhancement – shape/dtype, colour support, tiny images."""

import numpy as np
import pytest

from utils import enhancement


@pytest.mark.parametrize("name", list(enhancement.ENHANCEMENT_METHODS))
def test_shape_and_dtype_gray(name, gray):
    out = enhancement.ENHANCEMENT_METHODS[name](gray)
    assert isinstance(out, np.ndarray)
    assert out.dtype == np.uint8
    assert out.shape == gray.shape


@pytest.mark.parametrize("name", list(enhancement.ENHANCEMENT_METHODS))
def test_shape_and_dtype_color(name, color):
    out = enhancement.ENHANCEMENT_METHODS[name](color)
    assert out.dtype == np.uint8
    assert out.shape == color.shape  # colour is preserved (3 channels)


@pytest.mark.parametrize("name", list(enhancement.ENHANCEMENT_METHODS))
def test_tiny_images_do_not_crash(name, tiny_gray, tiny_color):
    enhancement.ENHANCEMENT_METHODS[name](tiny_gray)
    enhancement.ENHANCEMENT_METHODS[name](tiny_color)


def test_gamma_one_is_identity(gray):
    out = enhancement.gamma_correction(gray, gamma=1.0)
    assert np.array_equal(out, gray)


def test_clahe_rejects_bad_clip_limit(gray):
    with pytest.raises(ValueError):
        enhancement.clahe(gray, clip_limit=0)


def test_clahe_rejects_bad_tile_grid(gray):
    with pytest.raises(ValueError):
        enhancement.clahe(gray, tile_grid_size=0)


def test_gamma_rejects_non_positive(gray):
    with pytest.raises(ValueError):
        enhancement.gamma_correction(gray, gamma=0)


def test_histogram_equalization_spreads_range(gray):
    out = enhancement.histogram_equalization(gray)
    # A linear ramp equalized globally must stay monotonic and non-degenerate.
    assert out.min() == 0 and out.max() == 255
