"""Supplementary tests. Run with python -m unittest checks.test_v2."""
import json
import unittest
from pathlib import Path

import numpy as np
from adaptive import bound, compact, guard, risk_limit
from policy import quantile, allocate, grid, evaluate
from datetime import date, timedelta

cfg = json.loads(Path(__file__).resolve().parents[1].joinpath("settings.json").read_text())


class V2Tests(unittest.TestCase):
    def test_strict_count(self):
        self.assertEqual([risk_limit(n,.05) for n in (20,30,40,41)],[0,1,1,2])

    def test_budget(self):
        q = grid(cfg)
        for misses in (0,1,2):
            floor = guard(25,20,[-2,4],misses,cfg,"hard")
            self.assertEqual(allocate(20,floor,q,cfg),65 if misses else 25)
        self.assertEqual(allocate(70,90,q,cfg),65)
        self.assertGreater(guard(21,20,[-2,4],1,cfg,"prudent"),21)

    def test_guard_changes_after_miss(self):
        args = (10,np.linspace(-2,7,120),cfg["initial_alpha"],20)
        lo,a = bound(*args,0,cfg,quantile)
        hi,b = bound(*args,1,cfg,quantile)
        self.assertGreaterEqual(hi,lo)
        self.assertGreater(a,b)

    def test_temporal(self):
        days=[(date(2022,1,1)+timedelta(i)).isoformat() for i in range(300)]
        rng=np.random.default_rng(5)
        f={k:rng.uniform(.1,1,(len(days),5)) for k in [False, True]}
        y=rng.uniform(10,30,len(days))
        params=dict(cfg,test_days=60,epochs=6)
        def before():
            rows=evaluate("base",days,f,y,params)
            self.assertTrue(all(r["misses_before"]==0 for r in rows if r["day"] in (days[240],days[270])))
            return [(r["reserve"],r["upper"],r["point"]) for r in rows if r["day"]<=days[275]]
        prev=before()
        x=compact(f[True],days)
        y[275:]=999
        f[True][275:]=111
        np.testing.assert_array_equal(x[:276],compact(f[True],days)[:276])
        self.assertEqual(prev,before())

    def test_rolling_across_boundaries(self):
        from checks.rolling import replay,metrics
        rows=[dict(case="test",day=str(j),fold=j//30+1,y=32 if j in [29,30,59] else 10,
                   point=10,upper=21,reserve=21,oracle=10) for j in range(60)]
        record=replay(rows,cfg,"ROLL_MAX")
        self.assertEqual(record[29]["violated"],1)
        self.assertEqual(record[30]["reserve"],65)
        self.assertEqual(record[59]["reserve"],21)
        self.assertEqual(metrics(record,dict(cfg,test_days=60))["rolling_failed"],0)
        rows[30]["y"]=80
        self.assertEqual(replay(rows,cfg,"ROLL_MAX")[30]["violated"],1)

    def test_rolling_no_lookahead(self):
        from checks.rolling import replay
        rows=[dict(case="test",day=str(j),fold=j//30+1,y=31,point=10,upper=16,
                   reserve=16,oracle=31) for j in range(60)]
        before=replay(rows,cfg,"ROLL")
        rows[35]["y"]=1000
        after=replay(rows,cfg,"ROLL")
        self.assertEqual(before[35]["reserve"],after[35]["reserve"])
        self.assertEqual(before[:35],after[:35])
