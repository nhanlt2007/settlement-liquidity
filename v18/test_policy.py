import unittest
import numpy as np
from v13.data import source,scenario
from v18.forecast import forecast
from v18.model import load,predict,policy,replay,floor
from v18.validate import TEST
from v18.cache import DEV
from v18.search import simulate


class TestRiskFloor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = source(DEV[0])[3]
        cls.spec = load()

    def test_split(self):
        self.assertEqual(self.spec['development'],DEV)
        self.assertEqual(len(set(DEV)),390)
        self.assertEqual(len(set(TEST)),180)
        self.assertTrue(set(TEST).isdisjoint(DEV))
        self.assertEqual(self.spec['models']['V18']['repeats'],0)
        self.assertLessEqual(self.spec['models']['V18']['risk'],1)

    def test_causal(self):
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
                for u,v in zip(a[1:3],b[1:3],strict=True):
                    np.testing.assert_array_equal(u[:113],v[:113])
                if a[3] is not None:
                    for u,v in zip(a[3],b[3],strict=True):
                        np.testing.assert_array_equal(u[:113],v[:113])

    def test_slot_cap(self):
        d,_ = scenario(self.raw,DEV[0],'clean')
        for k,n in [('gross',13),('orders',4)]:
            with self.assertRaises(ValueError):
                forecast(dict(d,**{k:np.ones((720,n))}))

    def test_floor_minimal(self):
        for c in ['merchant','outage','severe','shift']:
            d,_ = scenario(self.raw,DEV[0],c)
            p,x = forecast(d)
            self.assertTrue(np.all((p>=0)&(p<=1+1e-12)))
            for r in self.spec['models'].values():
                low,high,late,tau = policy(p,x,r)
                self.assertTrue(np.all(late>=high))
                for q,limit in [(high,tau),(late,tau*r['late'])]:
                    self.assertTrue(np.all((p[np.arange(240),q]<=limit)|(q==65)))
                    self.assertTrue(np.all((p[np.arange(240),q-1]>limit)|(q==0)))
        np.testing.assert_array_equal(floor(np.ones((2,66)),np.zeros(2)),[65,65])

    def test_reset_and_expiry(self):
        y = np.zeros(70)
        y[[0,28,58]] = 70
        q,state = replay(y,np.zeros(70,int),np.ones(70,int),np.full(70,2))
        np.testing.assert_array_equal(state[[1,24,25,28,29,57,58,59]],[29,6,5,2,29,1,0,29])
        np.testing.assert_array_equal(q[[24,25,57,58]],[1,2,2,0])

    def test_search_replay_with_repeats(self):
        rng = np.random.default_rng(18)
        y = rng.uniform(0,20,(4,240))
        low = rng.integers(10,20,(240,3,4))
        normal = rng.integers(15,25,960)
        late = normal+1
        actual,repeats,_ = simulate(y,low,normal,late,np.zeros((960,66)))
        for a in range(3):
            count = 0
            for i in range(4):
                sl = slice(i*240,(i+1)*240)
                q,n = replay(y[i],low[:,a,i],normal[sl],late[sl])
                np.testing.assert_array_equal(actual[a,i],q)
                count += ((n>0)&(q<y[i])).sum()
            self.assertEqual(count,repeats[a])
