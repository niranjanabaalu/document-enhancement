# tests/test_morphology.py
"""Tests for utils.morphology – shape/dtype, binary output, tiny images."""

import numpy as np
import pytest

from utils import morphology


@pytest.mark.parametrize("name", list(morphology.MORPHOLOGY_METHODS))
def test_classic_ops_shape_and_dtype(name, gray, color):
    for img in (gray, color):
        out = morphology.MORPHOLOGY_METHODS[name](img)
        assert out.dtype == np.uint8
        assert out.ndim == 2                  # colour is converted to gray
        assert out.shape == img.shape[:2]


@pytest.mark.parametrize("name", list(morphology.MORPHOLOGY_METHODS))
def test_classic_ops_tiny_images_do_not_crash(name, tiny_gray, tiny_color):
    morphology.MORPHOLOGY_METHODS[name](tiny_gray)
    morphology.MORPHOLOGY_METHODS[name](tiny_color)


def test_remove_small_components_drops_specks():
    img = np.full((20, 20), 255, dtype=np.uint8)   # background (ink = 0 convention)
    img[2, 2] = 0                                  # single-pixel speck
    img[10:14, 10:14] = 0                          # 4x4 blob (area 16)
    out = morphology.remove_small_components(img, min_size=10)
    assert set(np.unique(out)).issubset({0, 255})
    assert out[2, 2] == 255                        # speck removed
    assert out[10, 10] == 0                        # big component kept


def test_clean_binary_is_strictly_binary(gray):
    out = morphology.clean_binary(gray, min_size=5)
    assert out.dtype == np.uint8
    assert out.ndim == 2
    assert set(np.unique(out)).issubset({0, 255})


def test_clean_binary_tiny_images_do_not_crash(tiny_gray):
    out = morphology.clean_binary(tiny_gray)
    assert set(np.unique(out)).issubset({0, 255})


def test_remove_small_components_rejects_negative():
    with pytest.raises(ValueError):
        morphology.remove_small_components(np.zeros((5, 5), np.uint8), min_size=-1)
