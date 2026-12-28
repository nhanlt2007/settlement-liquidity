from pathlib import Path
import json
import unittest
import numpy as np

from v7.bounds import hindsight
from v7.dp import replay
from v8.model import rolling,signals,calibrated,quantile,limits,project,residuals
from v8.select import evaluate


class CalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = json.loads((Path(__file__).parent/'results/frozen.json').read_text())['models']['V8']
        rng = np.random.default_rng(302)
        cls.size = rng.normal(-.6,.12,720)
        cls.cash = np.column_stack((rng.normal(78,2,720),rng.lognormal(4.1,.14,720)))
        cls.data = signals(cls.size,cls.cash)

    def test_no_current_or_future_influence(self):
        size,cash = self.size.copy(),self.cash.copy()
        size[600:] += .75
        cash[600:,1] += 31
        after = signals(size,cash)
        for k in after:
            np.testing.assert_array_equal(after[k][:121],self.data[k][:121])
        self.assertFalse(np.allclose(after['mean'][121:],self.data['mean'][121:]))

    def test_shrinkage_and_empty_states(self):
        score = np.array([1.,3.,6.,8.,-1.])
        band = np.array([0,0,1,0,1])
        loc,sd,n = rolling(score,band,2,2)
        np.testing.assert_array_equal(n,[0,1,1])
        np.testing.assert_allclose(loc,[0,1.,2.])
        np.testing.assert_allclose(sd**2,[1,11/3-1,38/3-4])
        with self.assertRaises(ValueError):
            rolling(score,band,5)

    def test_signed_cdf_and_bias_direction(self):
        out = np.full(3,50.)
        mu = np.full(3,np.log(50.))
        sd = np.full(3,.1)
        gap = np.array([-5.,0.,5.])
        z = residuals(out,mu,sd,0.,gap)
        np.testing.assert_allclose(z,(mu-np.log(out-gap))/.1,atol=1e-10)
        prob = np.array([[.9,.45,.05]])
        shifted = calibrated(dict(prob=prob,loc=np.array([.4]),scale=np.ones(1)),'state')
        self.assertTrue((shifted>prob).all())

    def test_integer_quantiles_and_infeasible_case(self):
        prob = np.tile(np.linspace(1.,0.,66),(3,1))
        prob[1] = .5
        prob[2] = 0.
        np.testing.assert_array_equal(quantile(prob,prob[0,37]),[37,65,0])
        for mode in ('state','raw','global'):
            p = calibrated(self.data,mode)
            assert (np.diff(p,axis=1)<=1e-12).all()
            assert (quantile(p,.01)>=quantile(p,.05)).all()

    def test_projection_respects_bounds(self):
        table = np.tile(np.arange(30)+15,(2,1))
        lower = np.array([16,8])
        upper = np.array([20,12])
        safe = np.array([40,30])
        a = project(table,(lower,upper,safe))
        np.testing.assert_array_equal(a[:,0],[16,12])
        np.testing.assert_array_equal(a[:,1],[40,30])
        np.testing.assert_array_equal(a[:,-1],[44,44])
        with self.assertRaises(ValueError):
            project(table,(upper,lower,safe))

    def test_vectorized_search_matches_replay(self):
        rng = np.random.default_rng(453)
        table = rng.integers(18,45,size=(240,30))
        bands = np.array([limits(self.data,dict(self.params,tilt=t)) for t in (0.,.4)])
        y = rng.uniform(2,48,(1,240))
        prob = calibrated(self.data,'state')
        result = evaluate(table,bands,y,self.data,prob)
        for i,range_ in enumerate(bands):
            plan = project(table,range_)
            q,rem = np.array(list(replay(plan,y[0]))).T
            bad = np.convolve((q<y[0]).astype(int),np.ones(30),'valid')>=2
            self.assertEqual(int(bad.sum()),result['failed'][i])
            self.assertAlmostEqual(q.mean(),result['reserve'][i])
            self.assertAlmostEqual(hindsight(y[0],plan[:,0]),result['bound'][i])
            self.assertEqual(int(((q<y[0]) & (rem>0)).sum()),result['repeats'][i])

    def test_integrated_cap_affects_future_cost(self):
        from v7.dp import transition,solve
        from v8.model import MODEL
        from v8.constrained import profile,solve_cap,actions,ceiling
        prof = profile()
        params = dict(price=400,cap=.055,tilt=.3,method='state')
        constrained = solve_cap(prof,params)
        unbounded = solve(prof[0],400)
        np.testing.assert_array_equal(constrained[-1],unbounded[-1])
        self.assertFalse(np.allclose(constrained[0],unbounded[0]))
        _,joint = transition(self.data['x'],self.data['prob'],MODEL)
        plan = actions(self.data,joint,constrained,params)
        cap = ceiling(calibrated(self.data,'state'),self.data['mean'],params)
        self.assertTrue((plan[:,0]<=cap).all())
        self.assertTrue((plan[:,1:]>cap[:,None]).any())
        np.testing.assert_allclose(solve_cap(prof,dict(params,cap=0.)),unbounded,atol=1e-9)
