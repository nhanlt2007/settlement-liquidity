"""Numerical and causality checks for the published controller."""
import unittest
import numpy as np
from v21.model import BASE,TAU,bellman,encode,simulate,load,predict
from v21.audit import prediction,outcomes,rolling,TEST
from v13.data import source,scenario
from report import diagnostic


class Joint(unittest.TestCase):
    def test_bellman_reference(self):
        # Independent two-day enumeration, including both possible outcomes.
        rng = np.random.default_rng(123)
        c,r,p = rng.random((3,2,len(TAU)))
        trans = np.array([[.2,.8],[.6,.4]])
        model = dict(cost=c,regret=r,prob=p,transition=trans)
        policy,value = bellman(model,.1,4,horizon=2)
        v = np.zeros_like(value)
        for t in (1,0):
            future = trans@v
            for i,n in np.ndindex(v.shape):
                feasible = range(len(BASE),len(TAU)) if n else range(len(BASE))
                def objective(a):
                    return (.9*c[i,a]+2.3*r[i,a]+(1-p[i,a])*future[i,max(0,n-1)]
                            +p[i,a]*(future[i,29]+4*(n>0)))
                best = min(feasible,key=objective)
                self.assertEqual(policy[t,i,n],best)
                v[i,n] = objective(best)
        np.testing.assert_allclose(v,value)

    def test_mass_and_cap(self):
        p = np.array([[0.]*66,[1.]*66,[.8,.2]+[0.]*64])
        _,q,point = encode(p,np.zeros((3,4)))
        np.testing.assert_allclose(point,[0,66,.8*.5+.2])
        self.assertTrue((q[1]==65).all() and (q[0]==0).all())
        self.assertTrue((q[:,:len(BASE)].max(1)<=q[:,len(BASE):].min(1)).all())

    def test_windows_and_restart(self):
        y = np.zeros((2,61))
        y[0,[0,29]] = 1
        y[1,[0,30]] = 1
        np.testing.assert_array_equal(rolling(y).max(1),[2,1])
        hist = list(simulate(y,np.zeros(y.size,int),np.zeros((y.size,1)),np.zeros((1,61,1,30),int)))
        np.testing.assert_array_equal(hist[30][2].ravel(),[29,0])
        np.testing.assert_array_equal(hist[31][2].ravel(),[28,29])

    def test_metrics(self):
        out = prediction(np.array([-1.,2.,-3.]))
        self.assertEqual(out['mae'],2)
        self.assertEqual(out['mse'],14/3)
        self.assertAlmostEqual(out['rmse'],np.sqrt(14/3))
        self.assertAlmostEqual(out['bias'],-2/3)
        c,r = outcomes(np.array([0.,.05,1.6,67.]),np.array([3,1,1,65]))
        np.testing.assert_allclose(c,[3,1,8.2,89])
        np.testing.assert_allclose(r,[3,.4,3.1,0])
        rows = [(0,0,0,0,0,1,1,0,0),(1,1,1,0,0,0,1,0,0),(1,0,0,1,1,0,2,0,1)]
        self.assertAlmostEqual(diagnostic(rows)['aurc'],4/9)

    def test_no_lookahead(self):
        self.assertFalse(set(TEST)&set(load()['development']))
        d,y = scenario(source(161001)[3],161001,'shift')
        y = y[-240:].copy()
        original = list(predict(d,y))
        y[80:] = 100.
        for k,a in d.items():
            a[560+int(k in ('gross','orders')):] = 0
        for a,b in zip(original,predict(d,y),strict=True):
            for before,after in zip(a[1:],b[1:],strict=True):
                np.testing.assert_allclose(before[:81],after[:81],rtol=0,atol=1e-10)
