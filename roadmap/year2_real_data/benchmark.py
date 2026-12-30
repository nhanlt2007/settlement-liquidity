"""Walk-forward shadow evaluation on a single approved daily aggregate."""

import argparse
import json
import numpy as np
from scipy.stats import wasserstein_distance

from roadmap.locks import output, verify
from roadmap.preaudit_spo.lean import walk, forecast
from roadmap.preaudit_spo.metrics import GRID, cost, metrics
from .schema import asof, load


def plans(d, y, limits):
    decisions, point = walk(d, y[-240:], limits[-240:])
    warm = forecast({k: v[:480] for k, v in d.items()})[2]
    error = y[240:] - np.r_[warm, point]
    # Current-day residual is explicitly excluded, including at block boundaries.
    history = np.lib.stride_tricks.sliding_window_view(y[420:-1], 60)
    residual = np.lib.stride_tricks.sliding_window_view(error[180:-1], 60)
    actions = {
        "V24_LEAN": np.array([a["reserve"] for a in decisions]),
        "VaR95": np.quantile(history, 0.95, axis=1, method="inverted_cdf"),
        "CVaR95": np.sort(history, axis=1)[:, -3:].mean(1),
        "Rolling": history.mean(1) + 2 * history.std(1),
        "Stochastic": cost(history[:, :, None], GRID).mean(1).argmin(1),
        "CalibratedPoint": point
        + np.quantile(residual, 0.95, axis=1, method="inverted_cdf"),
    }
    q = {
        k: np.minimum(np.ceil(a).clip(0, 65), limits[-240:]).astype(int)
        for k, a in actions.items()
    }
    return q, point, decisions


def evaluate(data, lag_minutes):
    d, y, limits = asof(data, lag_minutes)
    q, point, decisions = plans(d, y, limits)
    test = y[-240:]
    stats = {k: metrics(test, v) for k, v in q.items()}
    for k, v in q.items():
        stats[k]["fold_cost"] = [
            float(cost(a, b).mean()) for a, b in zip(np.split(test, 4), np.split(v, 4))
        ]
    scores = np.array([a["probability"] for a in decisions])
    missed = test > q["V24_LEAN"]
    return dict(
        lag=lag_minutes,
        metrics=stats,
        mae=float(abs(test - point).mean()),
        brier=float(((scores - missed) ** 2).mean()),
        clipped=sum(a["reserve"] < a["requested"] for a in decisions),
        drift_w1=float(wasserstein_distance(y[:480], test)),
        missing=float(
            1 - ((d["gross"][-240:] > 0).sum() + (d["orders"][-240:] > 0).sum()) / 3600
        ),
    )


def paired(data):
    normal, late = [evaluate(data, lag) for lag in (0, 60)]
    sensitivity = {
        k: {m: v[m] - normal["metrics"][k][m] for m in ("cost", "regret", "tail")}
        for k, v in late["metrics"].items()
    }
    return dict(normal=normal, late=late, delta=sensitivity)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    args = parser.parse_args()
    verify()
    (output("local_benchmark") / "aggregate.json").write_text(
        json.dumps(paired(load(args.input)), indent=2) + "\n"
    )
    print("Shadow aggregates only. See reruns/local_benchmark/aggregate.json")
