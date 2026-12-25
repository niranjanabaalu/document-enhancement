# utils/metrics.py
"""Evaluation metrics for document binarization.

All metrics compare a *predicted* binary image against a *ground-truth* binary
image.  Convention used everywhere in this project:

* ink / text / foreground = dark pixels  (value 0 in a 0/255 image)
* background              = light pixels (value 255 in a 0/255 image)

Inputs may be 0/255 binary images or grayscale images; grayscale inputs are
thresholded at 128 so the metrics always work on a binary foreground.

Implemented metrics
-------------------
mse / psnr            – pixel error and peak signal-to-noise ratio.
precision/recall      – on the foreground (ink) pixels.
f_measure             – harmonic mean of precision and recall (beta = 1).
pseudo_f_measure      – F-measure in which the *recall* term is computed against
                        the skeleton of the ground truth (a ``ground-truth-free``
                        style proxy that is more forgiving of stroke thickness).
drd                   – Distance-Reciprocal Distortion Measure (Lu, Kot & Shi,
                        IEEE SPL 2004) using the normalised 5x5 weight matrix.
"""

from __future__ import annotations

import cv2
import numpy as np

from utils import image_utils


def _to_binary(img: np.ndarray) -> np.ndarray:
    """Return a 2-D ``uint8`` (0/255) binary image (ink = 0)."""
    gray = image_utils.to_gray(img)
    return np.where(gray < 128, 0, 255).astype(np.uint8)


def _match_shapes(pred: np.ndarray, gt: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Make sure both binary images have the same shape (nearest resize)."""
    pred_b, gt_b = _to_binary(pred), _to_binary(gt)
    if pred_b.shape != gt_b.shape:
        gt_b = cv2.resize(
            gt_b, (pred_b.shape[1], pred_b.shape[0]), interpolation=cv2.INTER_NEAREST
        )
    return pred_b, gt_b


def mse(img1: np.ndarray, img2: np.ndarray) -> float:
    """Mean squared error between two images (all pixels)."""
    a, b = _match_shapes(img1, img2)
    return float(np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2))


def psnr(img1: np.ndarray, img2: np.ndarray, max_val: float = 255.0) -> float:
    """Peak Signal-to-Noise Ratio in dB (``inf`` when the images are identical)."""
    error = mse(img1, img2)
    if error == 0:
        return float("inf")
    return float(10.0 * np.log10((max_val ** 2) / error))


def confusion_counts(pred: np.ndarray, gt: np.ndarray) -> dict:
    """Return TP/FP/FN/TN counts treating dark (ink) pixels as positive."""
    pred_b, gt_b = _match_shapes(pred, gt)
    p = pred_b < 128   # predicted ink
    g = gt_b < 128     # ground-truth ink
    tp = int(np.sum(p & g))
    fp = int(np.sum(p & ~g))
    fn = int(np.sum(~p & g))
    tn = int(np.sum(~p & ~g))
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn}


def precision(pred: np.ndarray, gt: np.ndarray) -> float:
    """Precision of the ink pixels (TP / (TP + FP)), 0.0 when undefined."""
    c = confusion_counts(pred, gt)
    denom = c["tp"] + c["fp"]
    return float(c["tp"] / denom) if denom else 0.0


def recall(pred: np.ndarray, gt: np.ndarray) -> float:
    """Recall of the ink pixels (TP / (TP + FN)), 0.0 when undefined."""
    c = confusion_counts(pred, gt)
    denom = c["tp"] + c["fn"]
    return float(c["tp"] / denom) if denom else 0.0


def f_measure(pred: np.ndarray, gt: np.ndarray, beta: float = 1.0) -> float:
    """F-measure ``(1 + b^2) * P * R / (b^2 * P + R)`` (beta = 1 by default)."""
    if beta <= 0:
        raise ValueError("beta must be positive.")
    p = precision(pred, gt)
    r = recall(pred, gt)
    if p + r == 0:
        return 0.0
    b2 = beta * beta
    return float((1 + b2) * p * r / (b2 * p + r))


def pseudo_f_measure(pred: np.ndarray, gt: np.ndarray) -> float:
    """Pseudo F-measure (p-FM).

    The recall term (``pRecall``) is the fraction of the *skeleton* of the
    ground-truth strokes that is covered by the prediction; the precision term
    is the standard precision.  ``pFM = 2 * pRecall * Precision / (pRecall +
    Precision)``.
    """
    from skimage.morphology import skeletonize

    pred_b, gt_b = _match_shapes(pred, gt)
    pred_ink = pred_b < 128
    gt_ink = gt_b < 128

    skeleton = skeletonize(gt_ink)
    skel_total = int(np.sum(skeleton))
    p_recall = float(np.sum(skeleton & pred_ink) / skel_total) if skel_total else 0.0
    p = precision(pred, gt)
    if p_recall + p == 0:
        return 0.0
    return float(2.0 * p_recall * p / (p_recall + p))


def _drd_weight_matrix(m: int = 5) -> np.ndarray:
    """Normalised distance-reciprocal weight matrix ``W_Nm`` (Lu et al., 2004).

    For ``m = 5`` this reproduces Table I of the paper::

        0.0256 0.0324 0.0362 0.0324 0.0256
        0.0324 0.0512 0.0724 0.0512 0.0324
        0.0362 0.0724 0      0.0724 0.0362
        0.0324 0.0512 0.0724 0.0512 0.0324
        0.0256 0.0324 0.0362 0.0324 0.0256
    """
    m = int(m) if int(m) % 2 == 1 else int(m) + 1
    center = m // 2
    w = np.zeros((m, m), dtype=np.float64)
    for i in range(m):
        for j in range(m):
            if i == center and j == center:
                continue
            w[i, j] = 1.0 / np.sqrt((i - center) ** 2 + (j - center) ** 2)
    return w / w.sum()


def _nubn(f: np.ndarray, block: int = 8) -> int:
    """Number of non-uniform ``block x block`` blocks in the ground truth."""
    h, w = f.shape
    nby, nbx = h // block, w // block
    if nby == 0 or nbx == 0:
        return 0
    trimmed = f[: nby * block, : nbx * block]
    reshaped = trimmed.reshape(nby, block, nbx, block).transpose(0, 2, 1, 3)
    reshaped = reshaped.reshape(nby, nbx, block * block)
    non_uniform = reshaped.min(axis=2) != reshaped.max(axis=2)
    return int(np.sum(non_uniform))


def drd(pred: np.ndarray, gt: np.ndarray) -> float:
    """Distance-Reciprocal Distortion Measure (lower is better).

    ``DRD = sum(DRD_k) / NUBN`` where the sum runs over the flipped pixels and
    ``NUBN`` is the number of non-uniform 8x8 blocks in the ground truth.
    Returns 0.0 when there are no flips or ``NUBN == 0``.
    """
    pred_b, gt_b = _match_shapes(pred, gt)
    f = (gt_b < 128).astype(np.uint8)    # ink = 1
    g = (pred_b < 128).astype(np.uint8)  # ink = 1
    flipped = np.argwhere(f != g)
    nubn = _nubn(f)
    if flipped.shape[0] == 0 or nubn == 0:
        return 0.0

    m = 5
    half = m // 2
    w = _drd_weight_matrix(m)
    h, w_img = f.shape
    padded = np.pad(f, half, mode="constant", constant_values=0)

    ys = flipped[:, 0]
    xs = flipped[:, 1]
    g_vals = g[ys, xs]  # value of the flipped pixel in the prediction

    drd_sum = np.zeros(flipped.shape[0], dtype=np.float64)
    for di in range(-half, half + 1):
        for dj in range(-half, half + 1):
            weight = w[di + half, dj + half]
            if weight == 0.0:
                continue
            ny, nx = ys + di, xs + dj
            valid = (ny >= 0) & (ny < h) & (nx >= 0) & (nx < w_img)
            neigh = padded[ny + half, nx + half]
            diff = np.abs(neigh.astype(np.int16) - g_vals.astype(np.int16)).astype(np.float64)
            drd_sum += weight * diff * valid

    return float(drd_sum.sum() / nubn)


def evaluate_all(pred: np.ndarray, gt: np.ndarray) -> dict:
    """Compute every supported metric for a prediction / ground-truth pair."""
    counts = confusion_counts(pred, gt)
    return {
        "mse": mse(pred, gt),
        "psnr": psnr(pred, gt),
        "precision": precision(pred, gt),
        "recall": recall(pred, gt),
        "f_measure": f_measure(pred, gt),
        "pseudo_f_measure": pseudo_f_measure(pred, gt),
        "drd": drd(pred, gt),
        **{k: counts[k] for k in ("tp", "fp", "fn", "tn")},
    }
