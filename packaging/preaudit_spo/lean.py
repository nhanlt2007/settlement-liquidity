"""Direct adapter to the frozen V24 LEAN controller, including repeat protection."""

from functools import cache
import numpy as np
from v21.model import encode
from v23.forecast import inputs
from v23.model import expected
from v24.model import action, load, solve, stage


@cache
def controller():
    f = load()
    spec = f["models"]["LEAN"]
    return spec["beta"], solve(f["stats"], **spec)


def forecast(d):
    p, x = inputs(d)
    g, _, point = encode(p, x)
    beta, table = controller()
    return p, g, point, stage(expected(p), beta), table


def step(f, i, day, remaining, limit):
    p, g, _, loss, table = f
    if not (0 <= remaining <= 29 and 0 <= day < 240 and 0 <= limit <= 65):
        raise ValueError("Invalid state")
    requested = int(action(p[i], loss[i], table[day, g[i], remaining]))
    q = min(limit, requested)
    return dict(reserve=q, requested=requested, probability=float(p[i, q]))


def walk(d, y, limits):
    if len(d["size"]) != 720 or len(y) != 240 or len(limits) != 240:
        raise ValueError("Expected 480 historical days and 240 test days")
    f = forecast(d)
    state = 0
    decisions = []
    for t in range(240):
        a = step(f, t, t, state, int(limits[t]))
        decisions.append(a)
        state = 29 if y[t] > a["reserve"] else max(0, state - 1)
    return decisions, f[2]


def demo_risk(document):
    # Only the 480 closed days are retained. No current or later closing input.
    from v13.data import source, scenario

    history, _ = scenario(source(251001)[3], 251001, "standard")
    d = {k: np.concatenate((v[:480], np.zeros_like(v[:1]))) for k, v in history.items()}
    for name, key in [("bookings", "gross"), ("outlays", "orders")]:
        amounts = [item["vnd"] / 1e6 for item in document[name]]
        d[key][-1, : len(amounts)] = amounts
    return step(forecast(d), -1, 0, 0, document["limit_vnd"] // 1_000_000)
