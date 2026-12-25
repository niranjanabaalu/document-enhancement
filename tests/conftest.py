# tests/conftest.py
"""Shared fixtures: tiny synthetic images (no external files needed)."""

import numpy as np
import pytest


@pytest.fixture
def gray() -> np.ndarray:
    """A 24x32 uint8 grayscale image with a horizontal intensity ramp."""
    row = np.linspace(0, 255, 32, dtype=np.uint8)
    return np.tile(row, (24, 1))


@pytest.fixture
def color(gray: np.ndarray) -> np.ndarray:
    """A 24x32x3 uint8 BGR image with distinct, correlated channels."""
    return np.stack([gray, gray[::-1], np.roll(gray, 5, axis=1)], axis=-1).astype(np.uint8)


@pytest.fixture
def tiny_gray() -> np.ndarray:
    """A 3x4 uint8 grayscale image (smallest realistic edge case)."""
    img = np.zeros((3, 4), dtype=np.uint8)
    img[0, 0] = 255
    img[1, 2] = 255
    return img


@pytest.fixture
def tiny_color(tiny_gray: np.ndarray) -> np.ndarray:
    """A 3x4x3 uint8 BGR image."""
    return np.stack([tiny_gray, tiny_gray, tiny_gray], axis=-1).astype(np.uint8)
