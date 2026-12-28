import json
import unittest
import numpy as np
from v11.data import instructions,disclose,ROOT
from v11.model import FILTER,conditional,curves,plan
from v11.select import choose,primary
from v5.forecast import state_space
from v9.model import loss_curve


class ScheduledTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(111)
        cls.size = rng.normal(-.6,.12,720)
        cls.orders = instructions(5,720)
        cls.gross = rng.lognormal(-.6,.55,(720,48))

    def test_history_equivalence(self):
        _,a,b,c,s,_ = conditional(self.size,self.orders[:,:0],self.gross[:,:0],.985)
        for x,y in zip((a,b,c),state_space(self.size,FILTER)):
            np.testing.assert_allclose(x,y,atol=1e-13)
        self.assertEqual(s,FILTER['pay_sd'])

    def test_causality(self):
        def forecast(size,orders,gross):
            return conditional(size,orders[:,:3],gross[:,:12],.985)
        alt = [a.copy() for a in (self.size,self.orders,self.gross)]
        alt[0][529:] += .2
        alt[1][:,3] += 100
        alt[2][:,12:] += 30
        alt[1][530:] += 1
        alt[2][530:] += .5
        a,b = forecast(self.size,self.orders,self.gross),forecast(*alt)
        for x,y in zip(a,b):
            np.testing.assert_array_equal(np.atleast_1d(x)[:530],np.atleast_1d(y)[:530])
        self.assertNotEqual(a[1][530],b[1][530])

    def test_disclosure(self):
        batch = [(i,0,0,1000000+i,500000-i) for i in range(96)]
        a = disclose([batch])
        b = disclose([[(*r[:4],-1) for r in batch]])
        np.testing.assert_array_equal(a,b)
        np.testing.assert_array_equal(a[0],(1000000+np.arange(48))/1e6)

    def test_known_expenses(self):
        _,a,_,_,noise,_ = conditional(self.size,self.orders,self.gross[:,:0],.985)
        np.testing.assert_array_equal(a,self.orders.sum(1))
        self.assertEqual(noise,0)

    def test_variance(self):
        prev = np.inf
        for k in (0,4,12,24,48):
            params = conditional(self.size,self.orders[:,:3],self.gross[:,:k],.985)
            self.assertLess(params[-1][-1],prev)
            prev = params[-1][-1]

    def test_quadrature(self):
        for s in (0,3,4):
            _,a,b,c,noise,_ = conditional(self.size,self.orders[:,:s],self.gross[:,:12],.985)
            args = a[-12:],b[-12:],c[-12:],noise
            loss,p,point = curves(*args)
            ref,prob = loss_curve(*args)
            np.testing.assert_allclose(loss,ref,atol=1e-6)
            np.testing.assert_allclose(p,prob,atol=1e-7)
            self.assertTrue((np.diff(p,axis=1)<=1e-12).all())
            self.assertTrue(np.all(np.abs(p.sum(1)-point)<1.01))

    def test_frozen_selection(self):
        f = json.loads((ROOT/'v11/results/frozen.json').read_text())
        self.assertEqual(primary(f['grid'],f['mse']['dev_regret']),f['primary'])
        self.assertEqual(len(f['grid']),40)
        self.assertTrue(all(not r['dev_failed'] for r in f['grid']))
        r = f['primary']
        self.assertEqual(choose([dict(r,dev_regret=0,dev_failed=1),
                                 dict(r,dev_regret=0,expected_repeats_per_path=1),r]),r)

    def test_guard_never_below_base(self):
        table = plan((np.arange(66)-20)[None,:]**2,np.zeros((1,66)),np.array([15]),1.)
        np.testing.assert_array_equal(table,np.full((1,30),20))
