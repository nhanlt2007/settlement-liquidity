"""Read locked outcomes. Only the two static comparators get new scores."""

import csv
import gzip
import json

import numpy as np
from roadmap import ROOT
from roadmap.locks import ARCHIVE, verify, output
from .metrics import metrics

METHODS = ("MSE", "V23", "V24_LEAN", "V25")
CASES = tuple(json.loads((ARCHIVE / "manifest.json").read_text())["cases"])


def records(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def labels(folder, case, start):
    with gzip.open(folder / case / "daily.csv.gz", "rb") as f:
        next(f)
        rows = [parts for r in f if b",MSE," in r and (parts := r.split(b",", 4))]
    if len(rows) != 96000 or any(
        int(r[0]) != start + i // 240 or int(r[2]) != i % 240
        for i, r in enumerate(rows)
    ):
        raise ValueError("Unexpected seed or day")
    return np.array([r[3] for r in rows], float).reshape(400, 240)


def frontier(rows):
    def vector(r):
        return np.array([r["regret"], r["cost"], r["tail"]])

    for r in rows:
        r["frontier"] = not any(
            (vector(s) <= vector(r)).all() and (vector(s) < vector(r)).any()
            for s in rows
        )


def compare():
    verify()
    summary = {(r["case"], r["method"]): r for r in records(ARCHIVE / "summary.csv")}
    train = ROOT / "v24/results/test"
    calibration = np.stack([labels(train, c, 241001) for c in CASES])
    var = int(min(65, np.ceil(np.quantile(calibration, 0.95, method="inverted_cdf"))))
    details = []
    for case in CASES:
        y = labels(ARCHIVE, case, 251001)
        base = summary[case, "MSE"]
        group = []
        for method in METHODS:
            src = summary[case, method]
            group.append(
                dict(
                    method=method,
                    regret=float(src["regret"]),
                    cost=float(src["cost"]),
                    failed=int(src["failed"]),
                    windows=int(src["windows"]),
                    worst=float(src["worst_rate"]),
                    tail=float(src["window_violation"]),
                )
            )
        for name, q in [("Fixed35", 35), ("StaticVaR95", var)]:
            group.append(dict(method=name, **metrics(y, q)))
        for row in group:
            dr = row["regret"] / float(base["regret"]) - 1
            dc = row["cost"] / float(base["cost"]) - 1
            row.update(
                case=case,
                dr=dr,
                dc=dc,
                safety=int(row["failed"] == 0),
                passed=int(row["failed"] == 0 and dr < 0 and dc < 0),
            )
            if (
                row["method"] in METHODS
                and int(summary[case, row["method"]]["pass_all"]) != row["passed"]
            ):
                raise ValueError("Changed gate")
        frontier(group)
        details.extend(group)
    pooled = []
    for method in dict.fromkeys(r["method"] for r in details):
        part = [r for r in details if r["method"] == method]
        r = dict(method=method, case="pooled", worst=max(p["worst"] for p in part))
        for k in ("cost", "regret", "tail"):
            r[k] = sum(s[k] for s in part) / len(part)
        for k in ("failed", "windows", "safety", "passed"):
            r[k] = sum(s[k] for s in part)
        pooled.append(r)
        for k, delta in [("cost", "dc"), ("regret", "dr")]:
            r[delta] = r[k] / pooled[0][k] - 1
    frontier(pooled)
    for src, r in zip(records(ARCHIVE / "comparison.csv"), pooled[:4], strict=True):
        if r["method"] != src["method"] or not all(
            np.isclose(float(src[k]), r[k], rtol=0, atol=1e-10)
            for k in ("cost", "regret", "passed", "failed", "windows")
        ):
            raise ValueError("Locked comparison mismatch")
    return dict(calibration_var=var, pooled=pooled, details=details)


if __name__ == "__main__":
    data = compare()
    (output("audit") / "comparison.json").write_text(json.dumps(data, indent=2) + "\n")
    for r in data["pooled"]:
        print(
            r["method"],
            "Safety",
            r["safety"],
            "ΔR",
            format(r["dr"], "+.3%"),
            "ΔC",
            format(r["dc"], "+.3%"),
            "Pass",
            r["passed"],
        )
