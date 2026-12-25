# tests/test_metrics.py
"""Tests for utils.metrics – PSNR, F-measure, pseudo-F-measure and DRD."""

import numpy as np
import pytest

from utils import metrics


@pytest.fixture
def gt():
    """A 40x40 binary ground truth (ink = 0) with a text-like block."""
    img = np.full((40, 40), 255, dtype=np.uint8)
    img[10:30, 10:30] = 0          # solid "ink" block
    img[5, 5:15] = 0               # thin line
    return img


@pytest.fixture
def color_gt(gt):
    return np.stack([gt, gt, gt], axis=-1).astype(np.uint8)


def test_mse_zero_for_identical(gt):
    assert metrics.mse(gt, gt) == 0.0


def test_psnr_infinite_for_identical(gt):
    assert metrics.psnr(gt, gt) == float("inf")


def test_psnr_zero_for_inverted(gt):
    inverted = (255 - gt).astype(np.uint8)
    assert metrics.psnr(inverted, gt) == pytest.approx(0.0, abs=1e-9)


def test_f_measure_one_for_identical(gt):
    assert metrics.f_measure(gt, gt) == pytest.approx(1.0)


def test_f_measure_zero_for_inverted(gt):
    inverted = (255 - gt).astype(np.uint8)
    assert metrics.f_measure(inverted, gt) == pytest.approx(0.0)


def test_precision_recall_one_for_identical(gt):
    assert metrics.precision(gt, gt) == pytest.approx(1.0)
    assert metrics.recall(gt, gt) == pytest.approx(1.0)


def test_pseudo_f_measure_one_for_identical(gt):
    assert metrics.pseudo_f_measure(gt, gt) == pytest.approx(1.0)


def test_drd_zero_for_identical(gt):
    assert metrics.drd(gt, gt) == 0.0


def test_drd_positive_when_different(gt):
    inverted = (255 - gt).astype(np.uint8)
    assert metrics.drd(inverted, gt) > 0.0


def test_drd_weight_matrix_matches_paper():
    w = metrics._drd_weight_matrix(5)
    expected_first_row = [0.0256, 0.0324, 0.0362, 0.0324, 0.0256]
    assert np.allclose(w[0], expected_first_row, atol=1e-4)
    assert np.isclose(w.sum(), 1.0)
    assert w[2, 2] == 0.0


def test_confusion_counts_on_identical(gt):
    counts = metrics.confusion_counts(gt, gt)
    assert counts["fp"] == 0 and counts["fn"] == 0
    assert counts["tp"] > 0


def test_shape_mismatch_is_resized(gt):
    small = np.full((20, 20), 255, dtype=np.uint8)
    # Must not raise even though the shapes differ.
    assert np.isfinite(metrics.psnr(small, gt))


def test_color_and_gray_inputs(gt, color_gt):
    # A colour prediction is reduced to grayscale before comparison.
    assert metrics.f_measure(color_gt, gt) == pytest.approx(1.0)


def test_evaluate_all_keys(gt):
    result = metrics.evaluate_all(gt, gt)
    for key in ("mse", "psnr", "precision", "recall", "f_measure",
                "pseudo_f_measure", "drd", "tp", "fp", "fn", "tn"):
        assert key in result


def test_tiny_images_do_not_crash(tiny_gray, tiny_color):
    for img in (tiny_gray, tiny_color):
        metrics.evaluate_all(img, tiny_gray)


def test_f_measure_rejects_bad_beta(gt):
    with pytest.raises(ValueError):
        metrics.f_measure(gt, gt, beta=0)
