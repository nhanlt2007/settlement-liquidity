"""Test policy compatibility, chronology, risk limits and end effects."""
import unittest
import numpy as np
from v13.data import source,scenario
from v14 import model as prior
from v15.model import DEV,policies,regime,base,guard,flexible,load


class TestSAFE(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d,_ = scenario(source(DEV[0])[3],DEV[0],'joint')
        cls.spec = load()
        cls.tables = policies(cls.d,cls.spec)

    def test_controls(self):
        old = prior.policies(self.d,prior.load())
        for k in ('V14','SAFE'):
            for a,b in zip(old[k],self.tables[k],strict=True):
                np.testing.assert_array_equal(a,b)

    def test_fresh_split(self):
        self.assertEqual(len(set(DEV)),75)
        self.assertTrue(set(self.spec['development']).isdisjoint(range(151001,151101)))
        self.assertEqual(self.spec['models']['V15']['limit'],.003)

    def test_late_information(self):
        d = {k:v.copy() for k,v in self.d.items()}
        for k in ('cancel','revision','size'):
            d[k][610:] = .81
        for k in ('gross','orders'):
            d[k][611:] = 0.
        now = policies(d,self.spec)
        for k in self.tables:
            for a,b in zip(now[k],self.tables[k],strict=True):
                np.testing.assert_array_equal(a[:131],b[:131])

    def test_slots(self):
        with self.assertRaises(ValueError):
            regime(dict(self.d,gross=np.ones((720,13))))
        with self.assertRaises(ValueError):
            regime(dict(self.d,orders=np.ones((720,4))))

    def test_terminal(self):
        p = np.tile([.6,.1],(240,1))
        loss = np.tile([0.,1.],(240,1))
        lo = base((loss,loss),p,.95,165,.55)
        self.assertEqual(lo[0],1)
        self.assertEqual(lo[-1],0)

    def test_guard(self):
        p = np.tile(np.linspace(1.,0.,66),(3,1))
        q = flexible(p,np.array([0.,.5,1.]),dict(tail=.01,upper=.25))
        np.testing.assert_array_equal(q,[guard(p,z)[0] for z in (.01,.05,.25)])
        self.assertEqual(guard(np.ones((1,66)),.0001)[0],65)
