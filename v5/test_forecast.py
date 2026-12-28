from pathlib import Path
import unittest
import json

import numpy as np

from v5.forecast import fit, distribution, curves
from v5.select import actions, schedule
from v5.audit import counts


class ForecastTests(unittest.TestCase):
    def setUp(self):
        self.frozen = json.loads((Path(__file__).parent/'results/frozen.json').read_text())
        rng = np.random.default_rng(23)
        self.size = rng.normal(-.6,.1,720)
        self.cash = rng.uniform(45,70,(720,2))

    def test_today_unknown(self):
        def pred():
            return distribution(self.size,self.frozen['parameters'],.5,self.cash[:,1],.75)
        first = pred()
        self.size[570:] += 1
        self.cash[570:] *= 2
        changed = pred()
        for a,b in zip(first[:3],changed[:3]):
            np.testing.assert_array_equal(a[:571],b[:571])
        for a,b in zip(first[:2],changed[:2]):
            self.assertNotEqual(a[571],b[571])

    def test_fit_date(self):
        sample = [(self.size,self.cash)]
        initial = fit(sample)
        self.cash[360:] *= 2
        self.size[360:] += 1
        self.assertEqual(fit(sample),initial)

    def test_schedule(self):
        for k in [0,.5,.75]:
            c,closing = schedule(self.cash,k)
            np.testing.assert_array_equal(c[:,0],self.cash[:,0])
            np.testing.assert_allclose(c[:,1],(1-k)*self.cash[:,1]+np.r_[0.,k*self.cash[:-1,1]])
            self.assertAlmostEqual(c[:,1].sum()+closing,self.cash[:,1].sum())

    def test_expectations(self):
        rng = np.random.default_rng(79)
        # Include demand clipped to zero and a substantial upper tail.
        out = np.array([55.,75.])
        mu = np.log([55.,55.])
        sd = np.array([.11,.11])
        loss,p,point = curves(out,mu,sd,2.)
        for i in range(2):
            y = np.maximum(0,rng.normal(out[i],2.,500000)-rng.lognormal(mu[i],sd[i],500000))
            self.assertAlmostEqual(point[i],y.mean(),delta=.035)
            opt = np.minimum(np.ceil(y),np.floor(y)+12*(y%1))
            for q in [0,5,17,32]:
                self.assertAlmostEqual(p[i,q],np.mean(y>q),delta=.004)
                diff = (q+12*np.maximum(y-q,0)-12*y)/np.maximum(1,opt)
                self.assertAlmostEqual(loss[i,q],diff.mean(),delta=.09)
        for params in self.frozen['models']['same'].values():
            base,high = actions(loss,p,point,params)
            self.assertTrue(np.all((0<=base)&(base<=high)&(high<=65)))

    def test_boundary_windows(self):
        miss = np.zeros(240,dtype=int)
        miss[[29,30]] = 1
        self.assertEqual(len(counts(miss)),211)
        self.assertEqual(sum(counts(miss)>=2),29)
        miss[[30,59]] = [0,1]
        self.assertEqual(max(counts(miss)),1)
