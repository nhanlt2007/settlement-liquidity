"""Closed-day scoring on independent paths. Currency unit is one million VND."""

import numpy as np

GRID = np.arange(66)


def cost(y, q):
    return q + 12 * np.maximum(y - q, 0)


def metrics(y, q):
    y = np.asarray(y, float)
    q = np.broadcast_to(q, y.shape)
    if (
        y.ndim not in (1, 2)
        or y.shape[-1] < 30
        or not np.isfinite(y).all()
        or (y < 0).any()
        or not ((q >= 0) & (q <= 65) & (q == np.floor(q))).all()
    ):
        raise ValueError("Invalid path")
    # The piecewise linear minimum on an integer grid is at a clipped neighbour.
    oracle = np.minimum(
        cost(y, np.floor(y).clip(0, 65)), cost(y, np.ceil(y).clip(0, 65))
    )
    c = cost(y, q)
    misses = np.lib.stride_tricks.sliding_window_view(y > q, 30, axis=-1).sum(-1)
    return dict(
        cost=float(c.mean()),
        regret=float(((c - oracle) / np.maximum(1, oracle)).mean()),
        failed=int((misses >= 2).sum()),
        windows=misses.size,
        worst=float(misses.max() / 30),
        tail=float((misses >= 2).mean()),
    )
