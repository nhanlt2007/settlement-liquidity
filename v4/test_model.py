from pathlib import Path
import json
import unittest
import numpy as np

from v4.model import apply, band, curves, decision_table, pool, select
from v4.rebalance import table


class GuardTests(unittest.TestCase):
    def setUp(self):
        folder=Path(__file__).resolve().parent/"results"
        frozen=json.loads((folder/"frozen.json").read_text())
        self.prior=frozen["prior"]
        self.policy=frozen["models"]["V4"]
        self.cap=json.loads((folder/"caps.json").read_text())["CAP"]
        self.size=np.random.default_rng(901).normal(-.6,.1,720)
        self.point=np.arange(12,dtype=float)+12

    def forecast(self):
        return curves(self.size,self.point,self.prior,.6)

    def test_future_and_today_unavailable(self):
        a,b=self.forecast()
        self.size[-7:]=10.
        c,d=self.forecast()
        np.testing.assert_array_equal(a[:6],c[:6])
        np.testing.assert_array_equal(b[:6],d[:6])
        self.assertFalse(np.allclose(a[6:],c[6:]))

    def test_held_out_days_dont_change_prior(self):
        cash=np.random.default_rng(707).uniform(35,85,(720,2))
        before=pool([(self.size,cash)])
        self.size[360:]=100
        cash[360:]=0
        self.assertEqual(pool([(self.size,cash)]),before)

    def test_quadrature_vs_independent_sampling(self):
        loss,prob=self.forecast()
        x=self.size
        mu=np.dot([1,np.sin(708*2*np.pi/7),np.cos(708*2*np.pi/7),*x[704:708][::-1]],self.prior["income"])
        out=np.dot([1,np.sin(708*2*np.pi/7),np.cos(708*2*np.pi/7)],self.prior["outflow"])
        out+=.6*(12-out+np.exp(mu+.5*self.prior['log_sd']**2))
        rng=np.random.default_rng(170)
        y=np.maximum(0,rng.normal(out,self.prior['out_sd'],250000)-rng.lognormal(mu,self.prior['log_sd'],250000))
        oracle=np.minimum(np.ceil(y),np.floor(y)+12*(y%1))
        for q in (5,15,26,42):
            self.assertAlmostEqual(prob[0,q],np.mean(y>q),delta=.005)
            actual=np.mean((q+12*np.maximum(y-q,0)-12*y)/np.maximum(1,oracle))
            self.assertAlmostEqual(loss[0,q],actual,delta=.05)

    def test_dynamic_counter_and_expiry(self):
        actions=np.tile([10,11,12,13,14,15],(90,1))
        y=np.zeros(90)
        y[[29,32]]=50
        records=list(apply(actions,y))
        self.assertEqual(records[29],(10,0,0))
        self.assertEqual(records[30],(15,29,5))
        self.assertEqual(records[33],(15,29,5))
        self.assertEqual(records[61],(11,1,1))
        self.assertEqual(records[62],(10,0,0))
        self.assertEqual([band(n) for n in [0,1,6,7,24,25,29]],[0,1,1,2,4,5,5])

    def test_tail_monotonic_and_budget(self):
        loss,prob=self.forecast()
        self.assertTrue(np.all(np.diff(prob,axis=1)<=1e-12))
        for q in [table(loss,prob,self.cap),decision_table(loss,prob,self.policy)]:
            self.assertTrue(np.all((q>=0)&(q<=65)))
            self.assertTrue(np.all(np.diff(q,axis=1)>=0))
        self.assertTrue(np.all(table(loss,np.ones_like(prob),self.cap)[:,1:]==65))

    def test_first_action_invariant_to_label(self):
        actions=decision_table(*self.forecast(),self.policy)
        a=list(apply(actions,np.zeros(12)))
        b=list(apply(actions,np.full(12,100.)))
        self.assertEqual(a[0],b[0])
        self.assertEqual(b[1][1],29)

    def test_event_penalty_monotone(self):
        loss,prob=self.forecast()
        self.assertTrue(np.all(select(loss,prob,800)>=select(loss,prob,8)))
