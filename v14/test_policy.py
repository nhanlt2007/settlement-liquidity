"""Boundary, causality and compatibility checks on synthetic development data."""
import unittest
import numpy as np
from v13 import model as prior
from v13.data import DEV,source,scenario
from v14.model import policies,load,objectives
from v14.search import trace


class PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d,_ = scenario(source(DEV[0])[3],DEV[0],'joint')
        cls.spec = load()
        cls.actual = policies(cls.d,cls.spec)

    def test_controls(self):
        comparison,_ = prior.policies(self.d,prior.load())
        for name in ('ECON','V13'):
            np.testing.assert_array_equal(self.actual[name][0],comparison[name][0])
            np.testing.assert_allclose(self.actual[name][1],comparison[name][1],atol=1e-10)

    def test_no_peeking(self):
        changed = {k:v.copy() for k,v in self.d.items()}
        for k in ('size','revision','cancel'):
            changed[k][600:] = 0.
        for k in ('gross','orders'):
            changed[k][601:] = 1.
        for name,(table,mean) in policies(changed,self.spec).items():
            np.testing.assert_array_equal(table[:121],self.actual[name][0][:121])
            np.testing.assert_allclose(mean[:121],self.actual[name][1][:121])

    def test_cap(self):
        with self.assertRaises(ValueError):
            policies(dict(self.d,gross=np.ones((720,13))),self.spec)

    def test_grid_cost(self):
        # A uniform distribution has linear survival and exact trapezoidal area.
        q = np.arange(66)
        _,cost = objectives((None,(1-q/65)[None,:],np.array([32.5]),None))
        np.testing.assert_allclose(cost[0]*20,q+6*(65-q)**2/65)

    def test_cross_boundary(self):
        zeros = np.zeros((240,66))
        for lag,failed in ((29,1),(30,0)):
            y = np.zeros((1,240))
            y[0,[29,29+lag]] = 2
            z = trace(y,y*0,y*0,zeros,zeros)
            self.assertEqual(z['failed'][0],failed)
            self.assertAlmostEqual(z['cost'][0],48/240)
