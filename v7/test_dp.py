import json
from pathlib import Path
import unittest
import numpy as np

from v6.select import V5
from v7.dp import (GRID,action_table,estimate,forecast,kernel,objectives,penalties,
                   replay,solve,transition)


class DynamicTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        frozen = json.loads((Path(__file__).parent/'results/frozen.json').read_text())
        cls.model = frozen['transition']
        cls.week = kernel(V5['parameters'],cls.model)

    def test_joint_marginals_and_rare_events(self):
        x = np.array([-.6,0,.55])
        p = np.tile([1.,.99,.5,.001,1e-8,0.],(3,1))
        t,j = transition(x,p,self.model)
        np.testing.assert_allclose(t.sum(1),1,atol=1e-13)
        np.testing.assert_allclose(j.sum(2),p,atol=1e-14)
        self.assertTrue(np.all(j>=0) and np.all(j<=t[:,None,:]+1e-14))
        self.assertLess(j[1,2]@GRID/p[1,2],t[1]@GRID)

    def test_independent_innovations(self):
        p = np.array([[1.,.4,.2,0.]])
        t,j = transition(np.array([.03]),p,dict(self.model,corr=0.))
        np.testing.assert_allclose(j,t[:,None,:]*p[:,:,None],atol=1e-14)

    def test_bellman_direct_sum(self):
        loss,prob,t,j = self.week[4]
        v = np.random.default_rng(1).normal(size=(len(GRID),30))
        price = penalties(60,.5)
        obj = objectives(loss,prob,t,j,v,price)
        for i,q,d in [(3,40,0),(11,25,2),(17,6,17),(1,60,29)]:
            direct = loss[i,q]
            for k in range(len(GRID)):
                direct += j[i,q,k]*(v[k,29]+price[d])
                direct += (t[i,k]-j[i,q,k])*v[k,max(0,d-1)]
            self.assertAlmostEqual(obj[i,q,d],direct,places=10)

    def test_two_day_horizon_against_enumeration(self):
        # Last two dates of the 240-day horizon are indices 718 and 719.
        lam = 280
        pen = penalties(lam,0.)
        last = self.week[719%7]
        value = (last[0][:,:,None]+last[1][:,:,None]*pen).min(1)
        prev = self.week[718%7]
        truth = objectives(*prev,value,pen).argmin(1)
        diff = solve(self.week,lam)
        np.testing.assert_array_equal(diff[-1],0)
        daily = action_table(prev[0],prev[1],prev[3],np.repeat(diff[-2:-1],len(GRID),0),lam)
        np.testing.assert_array_equal(daily,truth)
        self.assertTrue(np.any(daily[:,0]!=prev[0].argmin(1)))

    def test_counter_and_overbudget(self):
        table = np.tile(np.arange(30)+5,(80,1))
        y = np.zeros(80)
        y[[29,34]] = 70
        out = list(replay(table,y))
        self.assertEqual([out[i] for i in (29,30,34,35,63,64)],
                         [(5,0),(34,29),(30,25),(34,29),(6,1),(5,0)])

    def test_no_future_in_forecast_or_estimation(self):
        prior = V5['parameters']
        rng = np.random.default_rng(31)
        size = rng.normal(-.6,.13,720)
        cash = rng.uniform(42,78,(720,2))
        original = estimate([(size,cash)],prior)
        before = forecast(size,prior)
        size[510:] += .9
        cash[510:] *= .3
        after = forecast(size,prior)
        self.assertEqual(original,estimate([(size,cash)],prior))
        for a,b in zip(before[:4],after[:4]):
            np.testing.assert_array_equal(a[:511],b[:511])
        self.assertNotEqual(before[0][511],after[0][511])

    def test_hard_guard_is_in_the_recursion(self):
        free = solve(self.week,0)
        hard = solve(self.week,0,hard=True)
        np.testing.assert_allclose(free,0,atol=1e-10)
        self.assertGreater(hard[0,:,0].mean(),0)
        loss,p,_,j = self.week[0]
        table = action_table(loss,p,j,hard,0,hard=True)
        np.testing.assert_array_equal(table[:,1:],65)

    def test_offline_bound_matches_exhaustive_pair_search(self):
        from v7.bounds import hindsight
        # Days 0 and 30 may both be missed. Day 1 conflicts with each.
        for active in ((0,1,30),(0,1,29),(0,15,31)):
            y = np.zeros(32)
            y[list(active)] = [2.01,1.03,3.02]
            q = np.zeros(32,dtype=int)
            q[active[1]] = 1
            oracle = np.minimum(np.ceil(y),np.floor(y)+12*(y%1))
            best = np.inf
            from itertools import product
            for actions in product(range(5),repeat=3):
                plan = np.zeros(32,dtype=int)
                plan[list(active)] = actions
                if np.any(plan<q) or np.any(np.diff(np.flatnonzero(y>plan))<30):
                    continue
                opt = np.mean((plan+12*np.maximum(0,y-plan)-oracle)/np.maximum(1,oracle))
                best = min(best,opt)
            self.assertAlmostEqual(hindsight(y,q),best)
