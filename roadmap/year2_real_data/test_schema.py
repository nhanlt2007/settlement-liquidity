import copy
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from roadmap.preaudit_spo.stress import synthetic, fixture, locked_paths
from .schema import asof, load, validate, FIELDS, NOTICES
from .benchmark import plans, paired


class Ingestion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = fixture(synthetic(251001))
        cls.d, cls.y, cls.limits = asof(cls.data)
        cls.q, _, _ = plans(cls.d, cls.y, cls.limits)

    def test_formats(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "aggregate"
            with path.with_suffix(".csv").open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=FIELDS)
                w.writeheader()
                for r in self.data:
                    w.writerow(dict(r, **{k: json.dumps(r[k]) for k in NOTICES}))
            path.with_suffix(".jsonl").write_text(
                "".join(json.dumps(r) + "\n" for r in self.data)
            )
            pq.write_table(
                pa.Table.from_pylist(self.data), path.with_suffix(".parquet")
            )
            for ext in (".jsonl", ".csv", ".parquet"):
                self.assertEqual(load(path.with_suffix(ext)), self.data)

    def test_reject_pii_or_incomplete(self):
        for extra in (
            {"name": "x"},
            {"size": float("inf")},
            {"payment_status": "pending"},
            {"limit_vnd": -1},
            {"limit_at": self.data[0]["closed_at"]},
            {"closed_at": self.data[1]["asof"]},
            {"cancel": 1.1},
        ):
            with self.assertRaises(ValueError):
                validate([dict(self.data[0], **extra)] + self.data[1:])
        for bad in (self.data[1:], self.data[:1] * 720, self.data[:-1]):
            with self.assertRaises(ValueError):
                validate(bad)

    def test_strict_notice_schema_and_late_arrival(self):
        for k, n in zip(NOTICES, (12, 3)):
            r = copy.deepcopy(self.data[0])
            r[k] = [r[k][0]] * (n + 1)
            with self.assertRaises(ValueError):
                validate([r] + self.data[1:])
            for invalid in (dict(confirmed_at=None), dict(phone="x"), dict(vnd=True)):
                r = copy.deepcopy(self.data[0])
                r[k][0].update(invalid)
                with self.assertRaises(ValueError):
                    validate([r] + self.data[1:])
        r = copy.deepcopy(self.data[0])
        r["bookings"][0]["received_at"] = r["closed_at"]
        d, _, _ = asof(validate([r] + self.data[1:]))
        self.assertEqual(d["gross"][0, 0], 0)

    def test_replays_locked_actions(self):
        archived = locked_paths()[251001]
        self.assertEqual(list(zip(self.y[-240:], self.q["V24_LEAN"])), archived)

    def test_causal_close_and_future_perturbation(self):
        data = copy.deepcopy(self.data)
        for i, r in enumerate(data[530:], 530):
            r.update(size=-1.1, need_vnd=55000000, cancel=0.2, revision=2.2)
            if i > 530:
                r.update(bookings=[], outlays=[], limit_vnd=5000000)
        alt, _, _ = plans(*asof(validate(data)))
        for k, q in self.q.items():
            np.testing.assert_array_equal(q[:51], alt[k][:51])
            self.assertLessEqual(max(alt[k][51:]), 5)

    def test_lag_and_drift(self):
        r = paired(self.data)
        self.assertGreater(r["late"]["missing"], r["normal"]["missing"])
        self.assertGreater(r["normal"]["drift_w1"], 0)
        for k, stat in r["normal"]["metrics"].items():
            self.assertEqual(stat["windows"], 211)
            self.assertEqual(len(stat["fold_cost"]), 4)
        self.assertEqual(r["delta"]["VaR95"]["cost"], 0)
