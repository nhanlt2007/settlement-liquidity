from datetime import date, timedelta
import unittest

import numpy as np

from v3.blend import paths, candidate, decide

CFG = dict(window=30,alpha=.05,calibration=120,step_million=1,budget_million=65)
POLICY = dict(weight=.2,base=2.2,guard=3.75,tilt=0.)


class BlendTests(unittest.TestCase):
    def test_no_future_transactions_or_cash(self):
        n=480
        dates=[(date(2020,1,1)+timedelta(days=i)).isoformat() for i in range(n)]
        rng=np.random.default_rng(82)
        size=rng.normal(-.6,.1,n)
        cash=rng.uniform(50,85,(n,2))
        pts=np.full(120,20.)
        a=paths(dates,size,cash,pts,CFG)
        size[401:]+=3
        cash[401:]=300
        b=paths(dates,size,cash,pts,CFG)
        np.testing.assert_allclose(a[:42],b[:42])
        self.assertNotEqual(a[42,1],b[42,1])

    def test_calibration_is_disjoint(self):
        dates=[(date(2020,1,1)+timedelta(days=i)).isoformat() for i in range(480)]
        rng=np.random.default_rng(89)
        size=rng.normal(-.6,.1,480)
        cash=rng.uniform(50,85,(480,2))
        pts=np.full(120,20.)
        a=paths(dates,size,cash,pts,CFG)
        cash[240:360]=200
        b=paths(dates,size,cash,pts,CFG)
        np.testing.assert_array_equal(a[:30],b[:30])
        self.assertFalse(np.allclose(a[30:],b[30:]))

    def test_counter_crosses_fold_and_expires(self):
        y=np.zeros(65)
        y[29]=11
        y[30]=14
        got=list(decide([10]*65,[15]*65,y,CFG))
        self.assertEqual(got[29],(10,0))
        self.assertEqual(got[30],(15,1))
        self.assertEqual(got[58],(15,1))
        self.assertEqual(got[59],(10,0))

    def test_outcome_cannot_affect_today(self):
        y=np.zeros(50)
        a=list(decide([10]*50,[21]*50,y,CFG))
        y[3:]=99
        b=list(decide([10]*50,[21]*50,y,CFG))
        self.assertEqual(a[:4],b[:4])
        self.assertEqual(b[5],(21,2))

    def test_rounding_and_cap(self):
        x=np.array([[3.5,3.5,0,0],[63.,63.,8.,-.2],[-10.,-10.,1.,-.3]])
        low,high=candidate(x,POLICY,CFG)
        np.testing.assert_array_equal(low,[4,65,0])
        self.assertTrue(np.all(high>=low))
        self.assertTrue(np.all(high<=65))
