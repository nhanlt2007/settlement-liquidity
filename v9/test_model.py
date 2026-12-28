from functools import lru_cache
import unittest
import numpy as np
from v9.model import World,solve,joint_grid,loss_curve,policy,lower_bound
from v9.select import TARGET
from v7.dp import forecast
from v8.model import PRIOR


class RiskTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = World.fit(13)

    def test_absolute_regret_by_sampling(self):
        rng = np.random.default_rng(904)
        out = np.array([79.,79.])
        mu = np.log([58.,77.])
        loss,prob = loss_curve(out,mu,.091,2.3)
        self.assertTrue((loss>=0).all())
        for i in range(2):
            y = np.maximum(0,rng.normal(79.,2.3,350000)-rng.lognormal(mu[i],.091,350000))
            opt = np.minimum(np.ceil(y),np.floor(y)+12*(y%1))
            for q in [0,15,32,45]:
                sample = (q+12*np.maximum(y-q,0)-opt)/np.maximum(1,opt)
                self.assertAlmostEqual(loss[i,q],sample.mean(),delta=.055)
                self.assertAlmostEqual(prob[i,q],(y>q).mean(),delta=.005)

    def test_joint_and_stationary_law(self):
        w = self.world
        _,t,j = w.week[0]
        np.testing.assert_allclose(w.initial@t,w.initial,atol=1e-11)
        np.testing.assert_allclose(t.sum(1),1.,atol=1e-13)
        self.assertTrue((j>=0).all() and (j<=t[:,None,:]+1e-14).all())
        x = np.array([-.4,0,.4])
        p = np.tile([1.,.8,.03,1e-7,0],(3,1))
        _,j = joint_grid(x,p,w.grid,w.model)
        np.testing.assert_allclose(j.sum(2),p,atol=1e-13)

    def test_first_failure_vs_each_repeat_exact(self):
        # Three certain misses. Exactly one failed path and two repeats.
        w = World(np.zeros(1),{},[(np.zeros((1,1)),np.ones((1,1)),np.ones((1,1,1)))]*7,np.ones(1))
        for once in (True,False):
            r,_ = solve(w,7,once,days=3)
            self.assertEqual(r['risk'],1)
            self.assertEqual(r['repeats'],2)
            self.assertEqual(r['objective'],7 if once else 14)
            self.assertEqual(r['model_regret'],0)

    def test_small_world_by_independent_enumeration(self):
        p = np.array([.71,.15,.04])
        loss = np.array([.1,.35,.7])
        w = World(np.zeros(1),{},[(loss[None,:],np.ones((1,1)),p[None,:,None])]*7,np.ones(1))
        for once in (True,False):
            @lru_cache(None)
            def opt(days,d,failed):
                if not days:
                    return 0.
                penalty = 4. if d and not (failed and once) else 0.
                miss = penalty+opt(days-1,29,failed or d>0)
                ok = opt(days-1,max(0,d-1),failed)
                return min(loss+p*miss+(1-p)*ok)
            r,_ = solve(w,4,once,days=6)
            self.assertAlmostEqual(opt(6,0,False),r['objective'])
            if not once:
                self.assertAlmostEqual(r['model_regret']*6+4*r['repeats'],r['objective'])
            self.assertGreaterEqual(r['model_regret']+1e-12,r['relaxed'])

    def test_exact_two_day_failure_probability(self):
        w = World(np.zeros(1),{},[(np.zeros((1,1)),np.ones((1,1)),np.full((1,1,1),.2))]*7,np.ones(1))
        r,_ = solve(w,5,True,days=2)
        self.assertAlmostEqual(r['risk'],.04)
        self.assertAlmostEqual(r['objective'],.2)

    def test_dual_weak_bound(self):
        rows = [solve(self.world,p,once,days=36)[0] for p in (0,2,20,200,2000) for once in (True,False)]
        for r in rows:
            self.assertLessEqual(lower_bound(rows,r['risk'],36),r['model_regret']+1e-9)
            self.assertLessEqual(r['risk'],r['repeats']+1e-10)
        self.assertAlmostEqual((1-TARGET)**20,.95)
        self.assertAlmostEqual(rows[0]['model_regret'],rows[0]['no_constraint'])

    def test_causal_actions(self):
        w = self.world
        _,delta = solve(w,300,True,keep=True)
        def actions(x):
            level,a,b,c,s = forecast(x,PRIOR)
            loss,p = loss_curve(a[-240:],b[-240:],c[-240:],s)
            _,joint = joint_grid(level[-240:],p,w.grid,w.model)
            return policy(loss,joint,delta)
        x = np.random.default_rng(23).normal(-.6,.1,720)
        before = actions(x)
        x[575:] += .4
        after = actions(x)
        np.testing.assert_array_equal(before[:96],after[:96])
        self.assertFalse(np.array_equal(before[96:],after[96:]))
