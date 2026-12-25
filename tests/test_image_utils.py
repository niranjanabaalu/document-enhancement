# tests/test_image_utils.py
"""Tests for the image utility functions used in the Document Enhancement project.
These tests use tiny synthetic NumPy arrays to avoid any external image files.
"""
import numpy as np
from utils import image_utils

def test_convert_to_display_grayscale():
    gray = np.arange(9, dtype=np.uint8).reshape((3, 3))
    rgb = image_utils.convert_to_display(gray)
    # Should have shape (3,3,3) and be uint8
    assert rgb.shape == (3, 3, 3)
    assert rgb.dtype == np.uint8
    # All channels should be identical to the input gray values
    assert np.all(rgb[:, :, 0] == gray)
    assert np.all(rgb[:, :, 1] == gray)
    assert np.all(rgb[:, :, 2] == gray)

def test_resize_keep_aspect_upscale_not_needed():
    img = np.zeros((100, 200, 3), dtype=np.uint8)
    # max_dim larger than current max side -> should return a copy unchanged size
    out = image_utils.resize_keep_aspect(img, 300)
    assert out.shape == img.shape
    # Ensure it's a different object (copy)
    assert out is not img

def test_normalize_intensity_flat_image():
    # Image where all values are the same should become zeros
    flat = np.full((5,5), 128, dtype=np.uint8)
    norm = image_utils.normalize_intensity(flat)
    assert np.all(norm == 0)

def test_image_info():
    img = np.zeros((10,20,3), dtype=np.uint8)
    info = image_utils.image_info(img)
    assert info["height"] == 10
    assert info["width"] == 20
    assert info["channels"] == 3
    assert info["dtype"] == "uint8"
    assert info["size_bytes"] == img.nbytes


def test_convert_to_display_four_channel():
    # BGRA input must be converted to 3-channel RGB without error.
    bgra = np.zeros((4, 4, 4), dtype=np.uint8)
    rgb = image_utils.convert_to_display(bgra)
    assert rgb.shape == (4, 4, 3)
    assert rgb.dtype == np.uint8


def test_to_gray_from_color_and_gray():
    color = np.zeros((5, 5, 3), dtype=np.uint8)
    gray = image_utils.to_gray(color)
    assert gray.shape == (5, 5)
    assert gray.dtype == np.uint8
    # Grayscale input is returned as an (independent) copy.
    again = image_utils.to_gray(gray)
    assert again.shape == (5, 5) and again is not gray


def test_to_gray_from_four_channel():
    bgra = np.zeros((5, 5, 4), dtype=np.uint8)
    assert image_utils.to_gray(bgra).shape == (5, 5)


def test_ensure_uint8_clips_and_converts():
    values = np.array([[-10, 300, 128]], dtype=np.int16)
    out = image_utils.ensure_uint8(values)
    assert out.dtype == np.uint8
    assert out.tolist() == [[0, 255, 128]]


def test_encode_png_returns_png_bytes():
    img = np.zeros((4, 4), dtype=np.uint8)
    data = image_utils.encode_png(img)
    assert isinstance(data, bytes)
    assert data[:8] == b"\x89PNG\r\n\x1a\n"


def test_decode_image_roundtrip():
    img = np.full((6, 8, 3), 200, dtype=np.uint8)
    decoded = image_utils.decode_image(image_utils.encode_png(img))
    assert decoded.shape == img.shape
    assert np.all(decoded == img)


def test_decode_image_rejects_garbage():
    import pytest
    with pytest.raises(ValueError):
        image_utils.decode_image(b"not an image")


def test_tiny_image_helpers_do_not_crash():
    tiny = np.zeros((2, 2), dtype=np.uint8)
    assert image_utils.convert_to_display(tiny).shape == (2, 2, 3)
    assert image_utils.to_gray(tiny).shape == (2, 2)
    assert image_utils.ensure_uint8(tiny).shape == (2, 2)
    assert image_utils.image_info(tiny)["width"] == 2

