import unittest
import numpy as np
from v13.data import source,scenario
from v17.model import load,predict,simulate,bellman,inputs_for,options,safety_floor
from v17.cache import DEV
from v17.validate import TEST


class TestInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d,y = scenario(source(DEV[0])[3],DEV[0],'shift')
        cls.y = y[-240:]
        cls.spec = load()

    def test_holdout(self):
        self.assertEqual(self.spec['development'],DEV)
        self.assertTrue(set(DEV).isdisjoint(TEST))
        self.assertEqual(len(set(TEST)),150)
        self.assertEqual(self.spec['models']['V17']['repeats'],0)

    def test_no_future_information(self):
        d = {k:v.copy() for k,v in self.d.items()}
        for k in ('cancel','revision','size'):
            d[k][592:] = .51
        for k in ('gross','orders'):
            d[k][593:] = 0.
        y = self.y.copy()
        y[112:] = 70.
        before = predict(self.d,self.y,self.spec)
        after = predict(d,y,self.spec)
        for a,b in zip(before,after,strict=True):
            self.assertEqual(a[0],b[0])
            for x,z in zip(a[1:3],b[1:3],strict=True):
                np.testing.assert_array_equal(x[:113],z[:113])
            if a[3] is not None:
                for x,z in zip(a[3],b[3],strict=True):
                    np.testing.assert_array_equal(x[:113],z[:113])

    def test_slots(self):
        for k,n in [('orders',4),('gross',13)]:
            with self.assertRaises(ValueError):
                inputs_for(dict(self.d,**{k:np.ones((720,n))}))

    def test_restart_and_expiry(self):
        y = np.zeros((1,65))
        y[0,[0,25,55]] = 70.
        choices = np.tile(np.arange(10,1,-1),(65,1))
        q,state,bank,debit = simulate(y,np.zeros(65,int),choices,np.ones(65),1.,5)
        self.assertEqual(state[0,25],5)
        for t in [1,26,56]:
            self.assertEqual((state[0,t],bank[0,t]),(29,87))
        self.assertEqual((state[0,55],q[0,55],bank[0,55]),(0,0,0))
        self.assertTrue(np.all(debit[(state>0)&(state<=5)]==1))
        self.assertTrue(np.all(bank>=state))

    def test_dp_and_cap(self):
        for tilt in (0.,1.):
            v = bellman(tilt)
            for n in range(1,30):
                self.assertTrue(np.all(np.isinf(v[n,:n])))
                self.assertTrue(np.all(np.diff(v[n,n:])<=1e-10))
        p = np.ones((2,66))
        r = self.spec['models']['V17']
        q,_,adj = options(p,np.ones(2),np.zeros((2,4)),self.spec['scale'],r)
        self.assertTrue(np.all(q==65))
        self.assertTrue(np.all(safety_floor(p,r)==65))
        self.assertTrue(np.all(adj[:,65]>r['budget']))
