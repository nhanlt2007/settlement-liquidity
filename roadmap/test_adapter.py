import copy
import unittest
from unittest.mock import Mock, patch
import numpy as np
from roadmap.preaudit_spo import adapter
from roadmap.preaudit_spo.archive import frontier
from roadmap.preaudit_spo.metrics import metrics


class Gate(unittest.TestCase):
    def setUp(self):
        self.doc = adapter.sample("clean")
        self.gate = adapter.DocExtractor(adapter.Mock())
        self.risk = Mock(return_value=dict(requested=10, reserve=10, probability=0.001))

    def rejects(self, doc):
        result = self.gate.evaluate(doc, self.risk)
        self.assertEqual(result["status"], "ABSTAIN")
        self.assertFalse(result["execution"])
        self.assertIsNone(result["risk"])
        self.risk.assert_not_called()

    def test_mock_no_network(self):
        with (
            patch.object(adapter, "settings") as settings,
            patch.object(adapter, "post") as post,
        ):
            self.rejects(adapter.sample("dirty"))
            out = self.gate.evaluate(self.doc, self.risk)
            self.assertEqual(out["status"], "SHADOW")
            self.assertFalse(out["execution"])
            settings.assert_not_called()
            post.assert_not_called()

    def test_missing_mismatch_and_totals(self):
        for k in self.doc:
            self.rejects({a: b for a, b in self.doc.items() if a != k})
        for k, val in (
            ("fee_bps", 126),
            ("settled_vnd", 0),
            ("limit_vnd", True),
            ("evidence", ""),
            ("extra", 1),
        ):
            self.rejects(dict(self.doc, **{k: val}))
        self.doc["bookings"][0]["vnd"] += 100
        self.rejects(self.doc)

    def test_timestamp_boundaries(self):
        for k in ("outlays", "bookings"):
            for when in (
                None,
                "2025-04-25T08:00:01Z",
                "2025-04-25",
                "2025-01-25T08:00:00Z",
            ):
                doc = copy.deepcopy(self.doc)
                doc[k][0]["confirmed_at"] = when
                self.rejects(doc)
            doc = copy.deepcopy(self.doc)
            doc[k][0].pop("confirmed_at")
            self.rejects(doc)
            doc[k][0]["confirmed_at"] = adapter.ASOF
            self.assertFalse(adapter.check(doc))

    def test_slots(self):
        self.doc["bookings"] = [dict(self.doc["bookings"][0], vnd=100000)] * 12
        self.assertFalse(adapter.check(self.doc))
        for k in ("bookings", "outlays"):
            doc = copy.deepcopy(self.doc)
            doc[k].append(doc[k][0])
            self.rejects(doc)

    def test_bad_risk_never_executes(self):
        for result in (
            dict(requested=22, reserve=12, probability=0.1),
            dict(requested=5, reserve=5, probability=float("nan")),
            None,
        ):
            self.assertEqual(
                self.gate.evaluate(self.doc, lambda d: result)["status"], "ABSTAIN"
            )


class Score(unittest.TestCase):
    def test_one_and_two_misses_separate_paths(self):
        y = np.zeros((2, 30))
        y[0, -1] = y[1, 0] = 1
        self.assertEqual(metrics(y, 0)["failed"], 0)
        y[1, 1] = 1
        self.assertEqual(metrics(y, 0)["tail"], 0.5)

    def test_integer_oracle(self):
        y = np.linspace(0, 88, 120)
        q = np.arange(66)
        target = (q + 12 * np.maximum(y[:, None] - q, 0)).min(1)
        score = metrics(y, 20)
        self.assertAlmostEqual(
            score["regret"],
            np.mean((20 + 12 * np.maximum(y - 20, 0) - target) / np.maximum(1, target)),
        )

    def test_frontier_dominance_and_tie(self):
        rows = [
            dict(cost=c, regret=r, tail=t)
            for c, r, t in ((1, 1, 0), (1, 1, 0), (2, 1, 0), (0.9, 1, 0.1))
        ]
        frontier(rows)
        self.assertEqual([r["frontier"] for r in rows], [True, True, False, True])
