from itertools import product
import unittest
import numpy as np
from v24.bound import dual


class RiskBounds(unittest.TestCase):
    def test_lower_bound_matches_small_exact_program(self):
        grid = np.arange(66)
        p = np.array([np.maximum(0,65-grid)*a for a in (.04,.06)])
        p = np.clip(p,0,1)
        low = np.array([60,61])
        minimum = low+1
        for budget in range(2,10):
            exact = min(p[0,i]+p[1,j] for i,j in product(range(61,66),range(62,66))
                        if i+j<=budget+sum(low))
            lower,_ = dual(p,low,minimum,budget)
            self.assertLessEqual(lower,exact+1e-12)
            self.assertAlmostEqual(exact,lower,places=8)
        with self.assertRaises(ValueError):
            dual(p,low,minimum,1)
