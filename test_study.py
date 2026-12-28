import unittest
import numpy as np
import torch
from ledger import fee, reconcile, cash_target, verify, stress
from policy import allocate, design, grid, spo_plus, costs, quantile, evaluate
from report import diagnostic, blocks
from pathlib import Path
import json
from datetime import date,timedelta

C = json.loads(Path(__file__).with_name("settings.json").read_text())
UNIT = "M01 fee 100 bps"
ROW = (1,"2024-01-01","M01",10000,9900,"R",UNIT,100,.95,UNIT)


class Checks(unittest.TestCase):
    def test_half_up(self):
        self.assertEqual((fee(49,100),fee(50,100)),(0,1))

    def test_tolerance(self):
        for gap,expected in [(0,"AUTO"),(-1,"AUTO"),(1,"AUTO"),(-2,"REVIEW"),(2,"REVIEW")]:
            row = list(ROW)
            row[4] += gap
            self.assertEqual(reconcile(row,C,True)[0],expected)

    def test_fail_closed(self):
        for k,v,reason in [(6,None,"missing"),(9,None,"missing"),(6,"xyz","quote"),
                           (7,101,"number"),(8,.89,"confidence"),(2,"M02","clause")]:
            r = list(ROW)
            r[k] = v
            self.assertEqual(reconcile(r,C,True)[:2],("ABSTAIN",reason))

    def test_nested(self):
        self.assertEqual([stress(ROW,.02,"ocr"+s)[1] for s in "135"],[False,True,True])
        for k,reason in [("ocr5","quote"),("number5","number")]:
            self.assertEqual(reconcile(stress(ROW,.01,k)[0],C,True)[1],reason)

    def test_future(self):
        a,y = np.ones((15,5)), np.arange(15,dtype=float)
        d = [(date(2020,1,1)+timedelta(i)).isoformat() for i in range(15)]
        before = design(a,y,d)
        a[10:] = 1000
        y[10:] = 999
        np.testing.assert_equal(before[:11],design(a,y,d)[:11])

    def test_calibration(self):
        self.assertEqual(quantile(list(range(1,121)),.05),115)
        self.assertEqual(quantile([1,2],.05),np.inf)

    def test_delay(self):
        c = np.array([[100,30]]*50)
        for kind in ("delay","joint","outage"):
            y = cash_target(c,10,kind)*1e6
            self.assertAlmostEqual(y.sum(),3500)
            np.testing.assert_allclose(y[:10],70)

    def test_cost(self):
        q = grid(C)
        for u in (0,15.7,65,66):
            r = allocate(9.1,u,q,C)
            self.assertGreaterEqual(r,min(u,65))
            self.assertEqual(costs(9.1,r,C),min(costs(9.1,q[q>=min(u,65)],C)))

    def test_surrogate(self):
        q = torch.arange(66,dtype=torch.float64)
        y = torch.tensor([7.9,23.2,15.1],dtype=torch.float64)
        pred = torch.tensor([12.4,13.3,19.7],dtype=torch.float64,requires_grad=True)
        s = spo_plus(pred,y,q,C)
        real = costs(y.numpy()[:,None],q.numpy(),C)
        chosen = costs(pred.detach().numpy()[:,None],q.numpy(),C).argmin(1)
        self.assertTrue(np.all(s.detach().numpy()>=real[np.arange(3),chosen]-real.min(1)-1e-8))
        self.assertTrue(torch.autograd.gradcheck(lambda z:spo_plus(z,y,q,C),(pred,)))

    def test_ties(self):
        r = [(0,1,1,0,0,0,1,0,0),(0,0,0,0,0,1,1,0,0)]
        self.assertEqual(diagnostic(r)["aurc"],.5)
        self.assertEqual(diagnostic(r[::-1])["aurc"],.5)
        self.assertEqual(blocks(30,C).shape,(2000,30))

    def test_walk_forward(self):
        cfg = dict(C,epochs=5,window=4,test_days=4)
        days = [(date(2024,1,1)+timedelta(i)).isoformat() for i in range(250)]
        y = np.random.default_rng(1).uniform(10,30,len(days))
        f = {k:np.ones((len(days),5)) for k in [True,False]}
        def first():
            return [(r["point"],r["reserve"],r["upper"]) for r in evaluate("base",days,f,y,cfg)
                    if r["day"]==days[-4]]
        old = first()
        y[-4:] = 1e6
        self.assertEqual(old,first())
