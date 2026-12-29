"""Causality, guard-phase boundaries, first-failure screen and historical controls."""
import unittest
import numpy as np
from v7.dp import replay
from v13.data import source,scenario
from v15 import model as previous
from v16.model import DEV,policies,load,regime,plan,phase,hazard,forecast,inputs
from v16.search import countdown
from v16.recheck import verify


class TestProtection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d,_ = scenario(source(DEV[0])[3],DEV[0],'shift')
        cls.spec = load()
        cls.tables = policies(cls.d,cls.spec)

    def test_split(self):
        self.assertEqual(len(set(DEV)),175)
        self.assertEqual(self.spec['development'],DEV)
        self.assertTrue(set(DEV).isdisjoint(range(161001,161121)))

    def test_controls(self):
        old = previous.policies(self.d,previous.load())
        for k in ('V15','FLEX'):
            for a,b in zip(old[k],self.tables[k],strict=True):
                np.testing.assert_array_equal(a,b)

    def test_causality(self):
        d = {k:v.copy() for k,v in self.d.items()}
        for k in ('cancel','revision','size'):
            d[k][592:] = .51
        for k in ('gross','orders'):
            d[k][593:] = 0.
        now = policies(d,self.spec)
        for k in self.tables:
            for a,b in zip(now[k],self.tables[k],strict=True):
                np.testing.assert_array_equal(a[:113],b[:113])

    def test_slots(self):
        for k,n in [('orders',4),('gross',13)]:
            with self.assertRaises(ValueError):
                regime(dict(self.d,**{k:np.ones((720,n))}))

    def test_phase_thresholds(self):
        pars,ctx = forecast(self.d)
        v = inputs(pars)
        r = self.spec['models']['V16']
        actions,_ = plan(v,ctx,r)
        self.assertTrue(np.any(actions[:,1]!=actions[:,29]))
        for i in range(1,30):
            bound = hazard(v[2],ctx,r)*np.exp(r['decay']*phase(i))
            q = actions[:,i]
            self.assertTrue(np.all(q>=actions[:,0]))
            self.assertTrue(np.all((v[1][np.arange(240),q]<=bound)|(q==65)))
        np.testing.assert_array_equal(phase(np.array([1,9,10,19,20,29])),[1,1,0,0,-1,-1])

    def test_screen_matches_full_replay(self):
        rng = np.random.default_rng(16)
        for rate in (.001,.01,.1):
            y = rng.random((12,240))
            low = np.full(y.shape,1-rate)
            states = countdown(y,low).reshape(y.shape)
            for path,days in zip(y,states,strict=True):
                for high in (1.,1-rate/2):
                    arr = np.full((240,30),high)
                    arr[:,0] = 1-rate
                    # Independent floating comparison, no rounding to integer reserves.
                    state = 0
                    for i,z in enumerate(path):
                        self.assertEqual(state,days[i])
                        if z>arr[i,state] and state:
                            break
                        state = 29 if z>arr[i,state] else max(0,state-1)

    def test_repeat_and_replay(self):
        z = np.zeros(240)
        z[[29,58,88]] = 65
        t = np.tile(np.arange(30),(240,1))
        rows = [dict(point=0,reserve=q,**{'q'+str(k):k for k in range(30)}) for q,_ in replay(t,z)]
        verify(rows,t,np.zeros(240),z)
        self.assertEqual(rows[58]['reserve'],1)
        self.assertEqual(rows[59]['reserve'],29)
        self.assertEqual(rows[88]['reserve'],0)
        rows[60]['q13'] = 0
        with self.assertRaises(AssertionError):
            verify(rows,t,np.zeros(240),z)

    def test_group_floor(self):
        from v16.confirm import guarded
        pars,ctx = forecast(self.d)
        values = inputs(pars)
        spec = self.spec['models']['V16']
        old,_ = plan(values,ctx,spec)
        group = np.resize([.49,.5,.99],240)
        new,_ = guarded(values,ctx,group,spec)
        np.testing.assert_array_equal(new[:,0],old[:,0])
        np.testing.assert_array_equal(new[group<.5],old[group<.5])
        self.assertTrue(np.all(new>=old))
        lower = np.minimum(65,(values[1]>8e-5).sum(1))
        np.testing.assert_array_equal(new[group>=.5,1:],
            np.maximum(old[group>=.5,1:],lower[group>=.5,None]))
