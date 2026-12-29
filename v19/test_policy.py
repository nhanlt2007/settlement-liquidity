"""Regression tests for the price estimate, forecast, state and archived controls."""
import unittest
import numpy as np
from v13.data import source,scenario
from v17.model import inputs_for
from v18.model import predict as previous,load as legacy
from v19.cache import DEV
from v19.validate import TEST
from v19.model import load,inputs,policy,features,predict,trailing,replay


class TestActivation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = source(DEV[0])[3]
        cls.spec = load()

    def test_split(self):
        self.assertEqual(self.spec['development'],DEV)
        self.assertEqual(len(set(DEV)),570)
        self.assertEqual(len(set(TEST)),200)
        self.assertTrue(set(TEST).isdisjoint(DEV))
        main = self.spec['models']['V19']
        self.assertEqual(main['repeats'],0)
        self.assertLessEqual(main['risk'],1.5)

    def test_lookback_reset(self):
        x = np.arange(480,dtype=float)
        a = trailing(x,7.5)
        for i in (0,1,28,29,80,239,240,241,479):
            window = x[max(i-i%240,i-28):i]
            self.assertAlmostEqual(a[i],(window.sum()+7*7.5)/(len(window)+7))

    def test_history_and_maturity(self):
        d,_ = scenario(self.raw,DEV[0],'severe')
        p,x = inputs(d)
        _,_,price,horizon = features(p,x)
        self.assertEqual(price[-1],0.)
        self.assertAlmostEqual(price[0],7.5*sum((1-.009)**j for j in range(29)))
        self.assertEqual(horizon[-2],1)
        p[80:] = 0.
        now = features(p,x)[2]
        np.testing.assert_array_equal(price[:81],now[:81])
        self.assertTrue(np.isfinite(now).all())

    def test_causality(self):
        for c in ['joint','shift']:
            d,y = scenario(self.raw,DEV[0],c)
            x = {k:v.copy() for k,v in d.items()}
            for k in ('size','cancel','revision'):
                x[k][592:] = .4
            for k in ('gross','orders'):
                x[k][593:] = 0.
            z = y.copy()
            z[592:] = 70.
            before = predict(d,y[-240:],self.spec)
            after = predict(x,z[-240:],self.spec)
            for a,b in zip(before,after,strict=True):
                self.assertEqual(a[0],b[0])
                for u,v in zip((*a[1:3],*a[3]),(*b[1:3],*b[3]),strict=True):
                    np.testing.assert_array_equal(u[:113],v[:113])

    def test_old_controls(self):
        for c in ('shift','joint','severe'):
            d,y = scenario(self.raw,DEV[0],c)
            np.testing.assert_allclose(inputs(d)[0],inputs_for(d)[0][1],atol=1e-13,rtol=0)
            old = {a[0]:a[1:] for a in previous(d,y[-240:],legacy())}
            for name,low,q,diag in predict(d,y[-240:],self.spec):
                if name in ('V18','MOMENT','BEST'):
                    a,b,z = old[name]
                    np.testing.assert_array_equal([low,q],[a,b])
                    np.testing.assert_allclose(diag,z,atol=1e-12,rtol=0)

    def test_slot_cap(self):
        d,_ = scenario(self.raw,DEV[0],'clean')
        for k,n in [('gross',13),('orders',4)]:
            with self.assertRaises(ValueError):
                inputs(dict(d,**{k:np.ones((720,n))}))

    def test_minimal_floor(self):
        d,_ = scenario(self.raw,DEV[0],'merchant')
        p,x = inputs(d)
        for r in self.spec['models'].values():
            low,normal,late,tau = policy(p,x,r)
            for q,limit in [(normal,tau),(late,tau*r['late'])]:
                self.assertTrue(np.all((p[np.arange(240),q]<=limit)|(q==65)))
                self.assertTrue(np.all((p[np.arange(240),q-1]>limit)|(q==0)))
        y = np.zeros(240)
        y[[0,29]] = 70
        q,n = replay(y,low,normal,late)
        np.testing.assert_array_equal(n[[1,29,30,58,59]],[29,1,29,1,0])
