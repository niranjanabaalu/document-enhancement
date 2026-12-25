# tests/test_denoising.py
"""Tests for utils.denoising – shape/dtype, colour support, tiny images."""

import numpy as np
import pytest

from utils import denoising


@pytest.mark.parametrize("name", list(denoising.DENOISING_METHODS))
def test_shape_and_dtype_gray(name, gray):
    out = denoising.DENOISING_METHODS[name](gray)
    assert out.dtype == np.uint8
    assert out.shape == gray.shape


@pytest.mark.parametrize("name", list(denoising.DENOISING_METHODS))
def test_shape_and_dtype_color(name, color):
    out = denoising.DENOISING_METHODS[name](color)
    assert out.dtype == np.uint8
    assert out.shape == color.shape


@pytest.mark.parametrize("name", list(denoising.DENOISING_METHODS))
def test_tiny_images_do_not_crash(name, tiny_gray, tiny_color):
    denoising.DENOISING_METHODS[name](tiny_gray)
    denoising.DENOISING_METHODS[name](tiny_color)


def test_median_removes_salt_pepper():
    img = np.full((20, 20), 128, dtype=np.uint8)
    img[5, 5] = 0
    img[10, 10] = 255
    out = denoising.median_blur(img, ksize=3)
    assert out[5, 5] == 128 and out[10, 10] == 128


def test_even_kernel_is_forced_odd(gray):
    # An even kernel size must not raise – it is rounded up to the next odd.
    out = denoising.gaussian_blur(gray, ksize=4)
    assert out.shape == gray.shape


def test_non_local_means_rejects_non_positive_h(gray):
    with pytest.raises(ValueError):
        denoising.non_local_means(gray, h=0)
