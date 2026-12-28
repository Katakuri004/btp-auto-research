"""Baselines that never see the picture. They receive the TRUE boundary at visible columns (an advantage)."""
import numpy as np


def linear(y, vis, k=5):
    """Straight line between the visible ends of each gap (median of k points), constant beyond the last."""
    x = np.arange(len(y))
    i = np.where(vis)[0]
    if len(i) < 2:
        return np.full(len(y), np.nan)
    ys = y.copy()
    for j in np.where(np.diff(i) > 1)[0]:
        ys[i[j]] = np.median(y[i[max(0, j - k + 1):j + 1]])
        ys[i[j + 1]] = np.median(y[i[j + 1:j + 1 + k]])
    ys[i[0]], ys[i[-1]] = np.median(y[i[:k]]), np.median(y[i[-k:]])
    return np.interp(x, i, ys[i])


def kriging(y, vis, length, nugget, step=4, at=None):
    """Ordinary-kriging style interpolation with an exponential covariance. Returns mean and sd.

    `at` limits the prediction to a column mask. Other columns keep y (mean) and nan (sd).
    """
    mean, sd = np.array(y, float), np.full(len(y), np.nan)
    i, q = np.where(vis)[0], np.where(np.ones(len(y), bool) if at is None else at)[0]
    mean[q] = np.nan
    if len(i) < 8 or not len(q):
        return mean, sd
    i = i[::step]
    K = np.exp(-np.abs(i[:, None] - i[None]) / length) + nugget * np.eye(len(i))
    k = np.exp(-np.abs(q[:, None] - i[None]) / length)
    A = np.linalg.solve(K, np.c_[np.ones(len(i)), y[i], k.T])
    mu = A[:, 1].sum() / A[:, 0].sum()
    a = A[:, 1] - mu * A[:, 0]
    s2 = max((y[i] - mu) @ a / len(i), 1e-6)
    v = 1 + nugget - np.einsum("ij,ji->i", k, A[:, 2:]) + (1 - k @ A[:, 0]) ** 2 / A[:, 0].sum()
    mean[q], sd[q] = mu + k @ a, np.sqrt(s2 * np.clip(v, 1e-6, None))
    return mean, sd
