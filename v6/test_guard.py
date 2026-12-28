import json
from pathlib import Path
import unittest
import numpy as np
from v4.model import apply
from v5.forecast import curves
from v6.model import plan, reference
from v6.safety import cap_guard
from v6.select import OLD, replay


class GuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = json.loads((Path(__file__).parent/'results/frozen.json').read_text())['models']
        rng = np.random.default_rng(109)
        cls.args = curves(rng.normal(79,3,90),rng.normal(4.08,.12,90),np.full(90,.09),2.3)

    def test_discount_only_affects_protection(self):
        params = self.models['V6']
        table = plan(*self.args,params)
        flat = plan(*self.args,dict(params,discount=0.))
        prior = reference(*self.args,OLD)
        np.testing.assert_array_equal(table[:,0],prior[:,0])
        np.testing.assert_array_equal(table[:,0],flat[:,0])
        self.assertTrue(np.all(table<=flat))
        self.assertTrue(np.any(table<flat))
        self.assertTrue(np.all(table>=table[:,:1]))

    def test_batch_search_matches_sequential_decisions(self):
        y = np.random.default_rng(5).uniform(0,50,(3,30))
        tables = np.array([plan(*self.args,p) for p in self.models.values()])
        output = replay(y,*self.args[:2],tables[:,:,0],tables[:,:,1:],tables[0,:,0])
        for i,table in enumerate(tables):
            q = np.array([[a for a,_,_ in apply(t,path)] for path,t in zip(y,table.reshape(3,30,6))])
            self.assertAlmostEqual(float(q.mean()),output['reserve'][i])
            self.assertEqual(((q<y).sum(1)>1).sum(),output['failed'][i])
            self.assertAlmostEqual((q+12*np.maximum(0,y-q)).mean(),output['cost'][i])

    def test_unreachable_probability_and_exact_equality(self):
        prob = np.ones((3,66))
        prob[0,30:] = .00005
        prob[1,15:] = 0
        table = np.tile([10,20,20,20,20,20],(3,1))
        q = cap_guard(table,prob,.00005)
        np.testing.assert_array_equal(q[:,0],[10,10,10])
        np.testing.assert_array_equal(q[:,1],[30,20,65])
        self.assertEqual(list(apply(q,[10,11,67])),[(10,0,0),(10,0,0),(65,29,55)])

    def test_counter_not_reset_across_refits(self):
        table = plan(*self.args,self.models['V6'])
        y = np.zeros(90)
        y[[29,34]] = 70
        states = [r for _,r,_ in apply(table,y)]
        self.assertEqual([states[i] for i in [30,34,35,63,64]],[29,25,29,1,0])

    def test_prefix_invariance(self):
        early = tuple(a[:33] for a in self.args)
        for params in self.models.values():
            np.testing.assert_array_equal(plan(*self.args,params)[:33],plan(*early,params))

    def test_hindsight_bound_keeps_base_after_expiry(self):
        from v6.report import perfect_guard
        rows = [dict(y=9,oracle=9,q0=9) for _ in range(31)]
        for i in (0,29,30):
            rows[i] = dict(y=10.01,oracle=10.12,q0=9)
        free = (9+12*1.01-10.12)/10.12
        protected = (11-10.12)/10.12
        self.assertAlmostEqual(perfect_guard(rows),(2*free+protected)/31)
