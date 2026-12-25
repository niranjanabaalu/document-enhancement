# tests/test_binarization.py
"""Tests for utils.binarization – binary-only output, colour, tiny images."""

import numpy as np
import pytest

from utils import binarization


@pytest.mark.parametrize("name", list(binarization.BINARIZATION_METHODS))
def test_output_is_strictly_binary_gray(name, gray):
    out = binarization.BINARIZATION_METHODS[name](gray)
    assert out.dtype == np.uint8
    assert out.ndim == 2
    assert out.shape == gray.shape
    assert set(np.unique(out)).issubset({0, 255})


@pytest.mark.parametrize("name", list(binarization.BINARIZATION_METHODS))
def test_output_is_strictly_binary_color(name, color):
    out = binarization.BINARIZATION_METHODS[name](color)
    assert out.dtype == np.uint8
    assert out.ndim == 2                      # colour collapses to a mask
    assert out.shape == color.shape[:2]
    assert set(np.unique(out)).issubset({0, 255})


@pytest.mark.parametrize("name", list(binarization.BINARIZATION_METHODS))
def test_tiny_images_do_not_crash(name, tiny_gray, tiny_color):
    for img in (tiny_gray, tiny_color):
        out = binarization.BINARIZATION_METHODS[name](img)
        assert set(np.unique(out)).issubset({0, 255})


def test_global_threshold_separates_dark_and_light():
    img = np.array([[10, 250], [0, 255]], dtype=np.uint8)
    out = binarization.global_threshold(img, thresh=127)
    assert out[0, 0] == 0 and out[0, 1] == 255
    assert out[1, 0] == 0 and out[1, 1] == 255


def test_sauvola_rejects_bad_r(gray):
    with pytest.raises(ValueError):
        binarization.sauvola(gray, r=0)
