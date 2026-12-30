"""Read-only regime tests. Reconstruct the V13 shift case and verify its LEAN trace."""

import csv
from datetime import datetime, timedelta, timezone
import gzip
import json
import numpy as np
from v13.data import source, scenario
from roadmap.locks import ARCHIVE, output, verify
from roadmap.year2_real_data.schema import validate, asof
from roadmap.year2_real_data.benchmark import evaluate, paired
from .lean import walk

SEEDS = range(251001, 251009)
START = datetime(2024, 1, 1, 8, tzinfo=timezone.utc)


def stamp(v):
    return v.strftime("%Y-%m-%dT%H:%M:%SZ")


def synthetic(seed):
    return scenario(source(seed)[3], seed, "shift")


def fixture(path, case="shift"):
    d, y = path
    indices = np.arange(720)
    if case == "reverse":
        # Exchange whole 80-day episodes, preserving the order within each.
        indices[480:] = indices[480:].reshape(3, 80)[::-1].ravel()
    elif case not in ("shift", "drift"):
        raise ValueError(case)
    out = []
    for i, j in enumerate(indices):
        t = START + timedelta(days=i)
        drift = (i - 480) * 4 / 239 if i >= 480 and case == "drift" else 0
        r = dict(
            asof=stamp(t),
            limit_at=stamp(t - timedelta(hours=1)),
            limit_vnd=65000000,
            closed_at=stamp(t + timedelta(hours=10)),
            payment_status="settled",
            need_vnd=round(float(y[j] + drift) * 1e6),
            **{k: float(d[k][j]) for k in ("size", "cancel", "revision")},
        )
        for name, k in (("bookings", "gross"), ("outlays", "orders")):
            r[name] = [
                dict(
                    vnd=round(float(a) * 1e6),
                    confirmed_at=stamp(t - timedelta(minutes=125)),
                    received_at=stamp(t - timedelta(minutes=30 if s % 2 else 90)),
                )
                for s, a in enumerate(d[k][j])
                if a > 0
            ]
        out.append(r)
    return validate(out)


def locked_paths():
    archived = {s: [] for s in SEEDS}
    with gzip.open(ARCHIVE / "shift/daily.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            seed = int(r["seed"])
            if seed > max(SEEDS):
                break
            if r["method"] == "V24_LEAN":
                archived[seed].append((float(r["y"]), int(r["reserve"])))
    return archived


def replay():
    verify()
    archive = locked_paths()
    results = []
    for seed in SEEDS:
        path = synthetic(seed)
        data = fixture(path)
        d, y, limits = asof(data)
        decisions, _ = walk(d, y[-240:], limits[-240:])
        if list(zip(y[-240:], (a["reserve"] for a in decisions))) != archive[seed]:
            raise ValueError("LEAN trace mismatch")
        pair = paired(data)
        results.append(
            dict(
                seed=seed,
                shift=pair["normal"],
                lag=pair["late"],
                delta=pair["delta"],
                reverse=evaluate(fixture(path, "reverse"), 0),
                drift=evaluate(fixture(path, "drift"), 0),
            )
        )
    return results


if __name__ == "__main__":
    rows = replay()
    (output("audit") / "stress.json").write_text(json.dumps(rows, indent=2) + "\n")
    print(len(rows) * 240, "archived LEAN decisions matched")
