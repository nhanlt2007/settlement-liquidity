import json
import unittest
import numpy as np
from v10.data import ROOT,extract
from v10.forecast import VARIANTS,predict,distribution,fit
from v10.select import choose
from v7.dp import forecast
from v8.model import PRIOR


class ForecastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pars = json.loads((ROOT/'v10/results/frozen.json').read_text())['fit']
        rng = np.random.default_rng(12)
        cls.f = rng.normal(size=(720,10))*.01
        cls.f[:,0] -= .6
        cls.f[:,1:] += cls.pars['center']

    def test_observed_receipts(self):
        batches = [[(i,None,None,100000+i,95000+i) for i in range(96)]]
        f = extract(batches)
        self.assertAlmostEqual(np.exp(f[0,0]+f[0,2]),sum(row[4] for row in batches[0])/1e6)

    def test_no_lookahead(self):
        changed = self.f.copy()
        changed[516:] += .1
        for name in VARIANTS:
            orig = predict(self.f,self.pars,name)
            alt = predict(changed,self.pars,name)
            for a,b in zip(orig[:4],alt[:4]):
                np.testing.assert_array_equal(a[:517],b[:517])
            self.assertNotEqual(orig[2][517],alt[2][517])

    def test_legacy(self):
        for a,b in zip(predict(self.f,self.pars,'LEGACY'),forecast(self.f[:,0],PRIOR)):
            np.testing.assert_array_equal(a,b)

    def test_mixture(self):
        w,m,v = np.array(self.pars['mixture']).T
        self.assertAlmostEqual(w.sum(),1)
        self.assertAlmostEqual(w@m,0)
        self.assertTrue(np.all(v>0))
        _,loss,prob,mean = distribution([self.f],self.pars,'RIDGE1000')
        self.assertTrue(np.all(np.diff(prob,axis=1)<=1e-12))
        self.assertTrue(np.all((prob>=0)&(prob<=1)))
        self.assertTrue(np.all(loss>=0))
        self.assertTrue(np.all(mean>=0))
        self.assertTrue(np.all(abs(mean-prob.sum(1))<=1.01))

    def test_fit_excludes_future(self):
        rng = np.random.default_rng(14)
        n = 96
        rows = []
        for _ in range(4):
            f = self.f.copy()
            for i in range(1,len(f)):
                f[i,0] = -.6+.83*(f[i-1,0]+.6)+rng.normal(0,.06)
            f[:,0] += rng.normal(0,.055,len(f))
            c = np.column_stack((rng.normal(79,2.3,len(f)),np.exp(f[:,0]+f[:,2])))
            rows.append((f,c))
        old = fit(rows,n)
        for f,c in rows:
            f[360:] = np.nan
            c[360:] = np.nan
        self.assertEqual(old,fit(rows,n))

    def test_price_constraints(self):
        rows = [dict(dev_failed=bad,expected_repeats_per_path=risk,forecast_loss=k,dev_regret=k)
                for k,(bad,risk) in enumerate([(1,1),(0,.2),(0,.02),(0,.005)])]
        selected = choose(rows,.5)
        self.assertEqual(selected['V10'],rows[3])
        self.assertEqual(selected['BALANCED'],rows[2])
        self.assertEqual(selected['LEAN'],rows[1])
