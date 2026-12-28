import unittest
from pathlib import Path
import numpy as np
from v11.data import instructions
from v12.data import scenario as previous
from v12.select import score
from v13.data import scenario,blackout,CASES
from v13.model import load,params,features,context,policies
from v13.search import trace


class TwelveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(131)
        orders = instructions(317,720)
        cls.data = dict(orders=orders,gross=rng.lognormal(-.6,.55,(720,32)),
                        size=rng.normal(-.6,.1,720),paid=np.full((720,32),500000),
                        merchant=rng.integers(0,8,(720,32)),
                        cash=np.column_stack(((orders.sum(1)*1e6).astype(int),np.full(720,58000000))))

    def test_strict_cap(self):
        d,_ = scenario(self.data,1,'standard')
        too_many = dict(d,gross=np.pad(d['gross'],((0,0),(0,1))))
        for fn in (features,context,lambda x:params(x,1.)):
            with self.assertRaises(ValueError):
                fn(too_many)

    def test_hidden_slots_never_reach_forecast(self):
        changed = self.data['gross'].copy()
        changed[:,12:] = 0
        for case in CASES:
            d,_ = scenario(self.data,6,case)
            hidden,_ = scenario(dict(self.data,gross=changed),6,case)
            np.testing.assert_array_equal(features(d),features(hidden))
            np.testing.assert_array_equal(params(d,.5),params(hidden,.5))

    def test_same_cash_and_same_first_twelve(self):
        for name in ('clean','mild','standard','severe','shift'):
            a,y = scenario(self.data,9,name)
            b,z = previous(self.data,9,name)
            np.testing.assert_array_equal(y,z)
            np.testing.assert_array_equal(a['gross'],b['gross'][:,:12])
            np.testing.assert_array_equal(a['orders'],b['orders'])

    def test_delay_metric_only_uses_twelve(self):
        d,_ = scenario(self.data,23,'standard')
        np.testing.assert_array_equal(features(d)[:,5],(d['gross']==0).mean(1))

    def test_no_leakage(self):
        d,_ = scenario(self.data,13,'joint')
        alt = {k:v.copy() for k,v in d.items()}
        for k in ('size','revision','cancel'):
            alt[k][523:] += .07
        for k in ('orders','gross'):
            alt[k][524:] = 0.
        for fn in (features,context,lambda x:params(x,.5)):
            np.testing.assert_array_equal(fn(d)[:524],fn(alt)[:524])
        first = policies(d,load())[0]
        second = policies(alt,load())[0]
        for name,(table,point) in first.items():
            np.testing.assert_array_equal(table[:44],second[name][0][:44])
            np.testing.assert_allclose(point[:44],second[name][1][:44],rtol=0,atol=1e-10)

    def test_blackout_only_masks_input(self):
        for seed in (12,123,124):
            mask = blackout(seed,720)
            self.assertFalse(mask[:480].any())
            self.assertEqual(mask.sum(),15)
            for start,n in ((480,3),(560,5),(640,7)):
                self.assertEqual(np.convolve(mask[start:start+80],np.ones(n),'valid').max(),n)
            for a,b in [('standard','outage'),('merchant','joint')]:
                d,y = scenario(self.data,seed,a)
                f,z = scenario(self.data,seed,b)
                np.testing.assert_array_equal(y,z)
                for name in ('gross','orders'):
                    self.assertFalse(f[name][mask].any())
                    np.testing.assert_array_equal(d[name][~mask],f[name][~mask])

    def test_shared_reversal(self):
        one = dict(self.data,merchant=np.zeros((720,32),int))
        d,_ = scenario(one,523,'merchant')
        self.assertEqual(set(d['cancel']),{0.,1.})

    def test_independent_sweep_accounting(self):
        rng = np.random.default_rng(132)
        y = rng.uniform(0,50,(4,240))
        p = rng.random((960,66))
        low = rng.integers(10,40,(3,960))
        high = low+12
        batched = trace(y,low,high,p,p)
        for i in range(3):
            table = np.column_stack((low[i],np.tile(high[i,:,None],(1,29))))
            actual = score(y,table,p)
            for key,val in actual.items():
                self.assertAlmostEqual(val,batched[key][i])

    def test_disjoint(self):
        frozen = load()
        self.assertEqual(frozen['bookings'],12)
        self.assertTrue(set(frozen['development']).isdisjoint(range(131001,131021)))
