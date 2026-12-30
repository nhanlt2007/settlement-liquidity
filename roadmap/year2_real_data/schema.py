"""Closed input contract for one anonymized 720-day aggregate. No raw identifiers."""

import csv
from datetime import timedelta
import json
import math
from pathlib import Path

import numpy as np
from roadmap.preaudit_spo.adapter import timestamp, unique

FIELDS = (
    "asof",
    "limit_at",
    "limit_vnd",
    "bookings",
    "outlays",
    "closed_at",
    "payment_status",
    "size",
    "cancel",
    "revision",
    "need_vnd",
)
NOTICES = ("bookings", "outlays")
NUMBERS = ("size", "cancel", "revision")


def rows(path):
    path = Path(path)
    if path.suffix == ".parquet":
        import pyarrow.parquet as pq

        parquet = pq.ParquetFile(path)
        if (
            parquet.metadata.num_rows != 720
            or len(parquet.schema_arrow.names) != len(FIELDS)
            or set(parquet.schema_arrow.names) != set(FIELDS)
        ):
            raise ValueError("Invalid length")
        for batch in parquet.iter_batches(batch_size=120):
            yield from batch.to_pylist()
        return
    with path.open(encoding="utf8", newline="") as f:
        if path.suffix == ".jsonl":
            for line in f:
                yield json.loads(line, object_pairs_hook=unique)
        elif path.suffix == ".csv":
            reader = csv.DictReader(f, strict=True)
            if len(reader.fieldnames) != len(FIELDS) or set(reader.fieldnames) != set(
                FIELDS
            ):
                raise ValueError("Unexpected columns")
            for r in reader:
                for k in (*NOTICES, *NUMBERS, "limit_vnd", "need_vnd"):
                    r[k] = json.loads(r[k], object_pairs_hook=unique)
                yield r
        else:
            raise ValueError("Unsupported format")


def require(ok):
    if not ok:
        raise ValueError("Invalid daily ledger or timing")


def validate(records):
    """Reject unexpected fields including PII. Return only approved aggregate fields."""
    data = []
    for i, r in enumerate(records):
        require(i < 720 and type(r) is dict and set(r) == set(FIELDS))
        t = timestamp(r["asof"])
        if i == 0:
            start = t
            require(start.weekday() == 0)
        require(t == start + timedelta(days=i))
        require(
            timestamp(r["limit_at"])
            <= t
            < timestamp(r["closed_at"])
            < t + timedelta(days=1)
        )
        require(r["payment_status"] in ("settled", "reversed"))
        for k in ("limit_vnd", "need_vnd"):
            require(type(r[k]) is int and 0 <= r[k] <= 10**12)
        for k in NUMBERS:
            require(type(r[k]) in (int, float) and math.isfinite(r[k]))
        require(
            -20 <= r["size"] <= 20
            and 0 <= r["cancel"] <= 1
            and 0 <= r["revision"] <= 1e6
        )
        for k, cap in zip(NOTICES, (12, 3)):
            require(type(r[k]) is list and len(r[k]) <= cap)
            for notice in r[k]:
                require(
                    type(notice) is dict
                    and set(notice) == {"vnd", "confirmed_at", "received_at"}
                )
                require(type(notice["vnd"]) is int and 0 < notice["vnd"] <= 10**12)
                require(
                    timestamp(notice["confirmed_at"])
                    <= timestamp(notice["received_at"])
                )
        data.append(r)
    require(len(data) == 720)
    return data


def load(path):
    try:
        return validate(rows(path))
    except (ImportError, ModuleNotFoundError):
        raise RuntimeError("Parquet requires pyarrow") from None
    except Exception:
        raise ValueError("ABSTAIN: invalid or unreadable dataset") from None


def asof(data, lag_minutes=0):
    require(type(lag_minutes) is int and lag_minutes >= 0)
    d = {k: np.array([r[k] for r in data], float) for k in NUMBERS}
    d.update(gross=np.zeros((720, 12)), orders=np.zeros((720, 3)))
    for i, r in enumerate(data):
        cutoff = timestamp(r["asof"])
        lag = timedelta(minutes=lag_minutes if i >= 480 else 0)
        for field, key in zip(NOTICES, ("gross", "orders")):
            for j, x in enumerate(r[field]):
                if timestamp(x["received_at"]) + lag <= cutoff:
                    d[key][i, j] = x["vnd"] / 1e6
    limits = np.array([min(65, r["limit_vnd"] // 10**6) for r in data], int)
    y = np.array([r["need_vnd"] / 1e6 for r in data])
    return d, y, limits
