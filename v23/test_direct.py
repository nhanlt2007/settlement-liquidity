import unittest
import numpy as np
from v23.direct import play,prices,actions,spec
from v23.diagnostic import floors
from v23.model import expected
from v23.validate import TEST
from v23.confirmation_inputs import CONFIRM
from v23.cache import DEV


class DirectTests(unittest.TestCase):
    def test_price_and_terminal(self):
        pars = spec()
        price = prices(pars['beta'],pars['tau'])
        np.testing.assert_array_equal(price[-1],np.zeros(24))
        p = np.tile(np.exp(-np.arange(66)/3),(240,1))
        low,guard = actions(p,np.zeros(240,int),**pars)
        e = expected(p)[-1]
        b = pars['beta']
        self.assertEqual(low[-1],min(guard[-1],np.argmin((1-b)*e[:66]+23*b*e[66:])))
        self.assertTrue((low<=guard).all())
        self.assertFalse(set(CONFIRM).intersection([*DEV,*TEST]))

    def test_repeat_reset_and_oracle(self):
        base = np.zeros(240,int)
        y = base.copy()
        y[[0,12,42]] = 3
        q,n = play(y,base,np.full(240,2))
        self.assertEqual(list(n[[0,1,12,13,41,42]]),[0,29,18,29,1,0])
        guards = np.tile(np.r_[4,3,np.full(15,2)],(240,1))
        out = dict(floors(y,base,base,guards))
        self.assertEqual(out['day'][12],3)
        self.assertEqual(out['day'][13],2)
        self.assertEqual(out['cell'][13],3)
        self.assertEqual(out['integer'][13],0)
