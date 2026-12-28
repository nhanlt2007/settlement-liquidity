import unittest
import numpy as np
from v10.information import variance,simulate,SHOCK,STATIONARY,RHO,NOISE


class InformationTests(unittest.TestCase):
    def test_filter_limit(self):
        p = variance()
        self.assertTrue(SHOCK<p<STATIONARY)
        self.assertAlmostEqual(p,SHOCK+RHO**2/(1/p+1/NOISE))

    def test_independent_pairs(self):
        sample = list(simulate(np.random.default_rng(114),8192,variance()))
        self.assertEqual(len(sample),5)
        for _,_,mse,rps in sample:
            self.assertTrue(np.all(mse>=0))
            self.assertTrue(np.all((rps>=0)&(rps<=33)))
        base,previous,known,both,current = [mse.mean() for _,_,mse,_ in sample]
        self.assertLess(current,both)
        self.assertLess(both,min(previous,known))
        self.assertLess(max(previous,known),base)
        self.assertAlmostEqual(base-known,2.3**2,delta=1.)
