import unittest
import numpy as np
from v13.data import source,scenario
from v23.forecast import components,inputs
from v23.cache import DEV
from v23.model import options,expected,PRICES,load
from v23.prepare import TEST as BENCH
from v23.validate import TEST


class MixtureTests(unittest.TestCase):
    def test_mass_and_mean(self):
        r = np.array([0.,.03,.08,.03])
        s = np.array([0.,.45,.9,.45])
        x = list(components(r,s,np.array([0,1,1,0],bool),np.array([0,0,0,.6])))
        self.assertEqual(len(x),9)
        np.testing.assert_allclose(sum(w for w,_,_ in x),1.)
        np.testing.assert_allclose(sum(w*p for w,p,_ in x),[0,.03,.08,.084])

    def test_no_close_or_future(self):
        d,_ = scenario(source(DEV[0])[3],DEV[0],'shift')
        p,x = inputs(d)
        for key,v in d.items():
            v[500+int(key in ('orders','gross')):] = 0
        after,state = inputs(d)
        np.testing.assert_array_equal(after[:21],p[:21])
        np.testing.assert_array_equal(state[:21],x[:21])
        self.assertTrue(np.all((p>=0)&(p<=1)))
        self.assertTrue(np.all(np.diff(p,axis=1)<=1e-14))
        d['gross'] = np.zeros((720,13))
        with self.assertRaises(ValueError):
            inputs(d)

    def test_price_actions(self):
        p = np.array([np.exp(-np.arange(66)/v) for v in (1,2,6,16)])
        _,q,_ = options(p,np.zeros((4,4)))
        for i,price in enumerate(PRICES):
            best = (expected(p)[:,:66]+price*p).argmin(1)
            np.testing.assert_array_equal(q[:,i],np.minimum(q[:,-1],best))
        self.assertTrue(np.all(q[:,:16]<=q[:,16:].min(1,keepdims=True)))

    def test_cohorts(self):
        self.assertEqual(TEST,BENCH)
        self.assertEqual(len(set(DEV)),640)
        self.assertEqual(len(TEST),400)
        self.assertFalse(set(TEST)&set(DEV))
        self.assertEqual(load()['development'],DEV)
        self.assertEqual(list(load()['models']),['V23','SAFE','LEAN','OPEN'])
