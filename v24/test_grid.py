import unittest
import numpy as np
from v24.model import action,play,stage,solve,load,ladder,controllers,GRID
from v24.cohort import DEV,TEST
from v23.model import expected
from v21.model import encode,BASE


class GridTests(unittest.TestCase):
    def test_every_action_selectable(self):
        q = np.arange(66)
        for price in (0.,340000.):
            p = (q[None,:]<q[:,None]).astype(float)
            cost = q[None,:]+12*np.maximum(0,q[:,None]-q[None,:])
            np.testing.assert_array_equal(action(p,cost,np.full(66,price)),q)

    def test_scalar_argmin_and_causal_replay(self):
        rng = np.random.default_rng(441)
        p = np.exp(-np.arange(66)/rng.uniform(2,7,(240,1)))
        g,levels,_ = encode(p,np.zeros((240,4)))
        y = np.zeros(240)
        y[[2,15,45]] = 66
        _,b,table = controllers()[0]
        loss = stage(expected(p),b)
        base,q,n = play(p,loss,g,y,table)
        self.assertEqual(list(n[[2,3,15,16,44,45]]),[0,29,17,29,1,0])
        for t in range(240):
            for k,a in [(0,base[t]),(n[t],q[t])]:
                price = table[t,g[t],k]
                self.assertEqual(a,min(range(66),key=lambda j:loss[t,j]+price*p[t,j]))
        other = y.copy()
        other[15:] = 0
        np.testing.assert_array_equal(q[:16],play(p,loss,g,other,table)[1][:16])
        low,constrained,_ = ladder(p,loss,g,y,table,levels[:,len(BASE):])
        np.testing.assert_array_equal(low,base)
        self.assertTrue((constrained>=base).all())

    def test_terminal_and_cohorts(self):
        f = load()
        self.assertEqual(f['development'],DEV)
        self.assertFalse(set(TEST)&set(DEV))
        self.assertEqual(len(GRID),112)
        for spec in f['models'].values():
            table = solve(f['stats'],**spec)
            self.assertEqual(table.shape,(240,24,30))
            np.testing.assert_array_equal(table[-1,:,0],0.)
            np.testing.assert_array_equal(table[-1,:,1:],spec['penalty'])
            self.assertTrue((table[:,:,1:]>=table[:,:,:1]).all())
