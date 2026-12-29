"""Invariants for causal risk classification, rounding and guarded confirmation."""
import unittest
import numpy as np
from v13.data import source,scenario
from v18.model import replay
from v19.model import predict as old_predict,load as old_load
from v20.cache import DEV
from v20.confirm import CONFIRM,guarded
from v20.validate import TEST
from v20.model import classify,load,inputs,predict,plans,reduce_extra,apply


class TestConditionalCuts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = source(DEV[0])[3]
        cls.spec = load()

    def test_split(self):
        self.assertEqual(self.spec['development'],DEV)
        self.assertEqual(len(set([*DEV,*TEST,*CONFIRM])),770+240+240)
        for v in self.spec['models'].values():
            if v.get('budget') is not None:
                self.assertLessEqual(v['added_risk'],v['budget']+1e-6)

    def test_no_lookahead(self):
        for c in ['shift','joint']:
            d,y = scenario(self.raw,DEV[0],c)
            other = {k:v.copy() for k,v in d.items()}
            for k in ('size','cancel','revision'):
                other[k][592:] = .3
            for k in ('gross','orders'):
                other[k][593:] = 0.
            later = y.copy()
            later[592:] = 70.
            for spec in (self.spec,guarded(self.spec)):
                before = predict(d,y[-240:],spec)
                after = predict(other,later[-240:],spec)
                for a,b in zip(before,after,strict=True):
                    self.assertEqual(a[0],b[0])
                    for u,v in zip((*a[1:3],*a[3]),(*b[1:3],*b[3]),strict=True):
                        np.testing.assert_array_equal(u[:113],v[:113])

    def test_legacy_and_zero(self):
        for c in ('severe','joint'):
            d,y = scenario(self.raw,DEV[0],c)
            saved = {m:(a,b) for m,a,b,_ in old_predict(d,y[-240:],old_load())}
            for name,low,q,_ in predict(d,y[-240:],self.spec):
                if name in ['V19','HYBRID']:
                    np.testing.assert_array_equal([low,q],saved[name])
            plan = plans(*inputs(d))
            np.testing.assert_array_equal(apply(plan,dict(cuts=[0]*108)),plan[:3])

    def test_round_half_up(self):
        a = np.array([1,3,7,9])
        b = np.array([2,6,10,9])
        np.testing.assert_array_equal(reduce_extra(a,b,50),[2,5,9,9])
        q = np.stack([reduce_extra(a,b,i) for i in range(81)])
        self.assertTrue(np.all(np.diff(q,axis=0)<=0))
        self.assertTrue(np.all(q>=a))

    def test_priority_and_boundaries(self):
        p = np.tile(np.array([2.5e-5,6e-5,7e-5])[:,None],(2,66))
        x = np.array([[0,0,0,0],[1,0,0,.5],[1,1,.9,.5],
                      [1,0,.5,0],[0,0,0,.4],[1,1,.9,1.]])
        b = np.tile([28,35,36],2)
        cell = classify(p,x,b,b,False)
        np.testing.assert_array_equal(cell,np.arange(6)*18+np.tile([0,4,8],2))
        np.testing.assert_array_equal(classify(p,x,b,b,True),cell+9)

    def test_guard_only_noisy_late(self):
        g = guarded(self.spec)['models']
        original = self.spec['models']['V20']['cuts']
        self.assertEqual(original,g['V20']['cuts'])
        self.assertEqual(g['V20G']['cuts'],original[:27]+[0]*9+original[36:])
        self.assertGreater(sum(original[27:36]),0)

    def test_repeat_restarts_guard(self):
        y = np.zeros(61)
        y[[0,29]] = 50.
        q,n = replay(y,np.zeros(61,int),np.ones(61,int),np.full(61,2))
        np.testing.assert_array_equal(n[[1,24,25,29,30,58,59]],[29,6,5,1,29,1,0])
        np.testing.assert_array_equal(q[[24,25,29,30,58,59]],[1,2,2,1,2,0])

    def test_hindsight_bound_against_exhaustive_cuts(self):
        from v20.bound import limits
        rng = np.random.default_rng(20)
        low = rng.integers(0,50,1000)
        q = low+rng.integers(0,16,1000)
        y = rng.random(1000)*q
        cells = rng.integers(0,108,len(q))
        actual = limits(y,low,q,cells)
        for k in range(108):
            keep = cells==k
            possible = [d for d in range(101) if np.all(
                low[keep]+np.floor(.5+(q[keep]-low[keep])*(100-d)/100)>=y[keep])]
            self.assertEqual(actual[k],max(possible))
