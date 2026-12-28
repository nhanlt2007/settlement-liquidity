import unittest
import numpy as np
from v11.model import conditional,inputs as previous_inputs
from v11.data import instructions
from v12.data import scenario
from v12.model import RATIO,forecast,inputs,lagged,reserve,signals
from v12.policies import load
from v12.select import score
from v9.select import metrics


class ReliabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(121)
        orders = instructions(333,720)
        cls.data = dict(orders=orders,gross=rng.lognormal(-.6,.55,(720,32)),
                        size=rng.normal(-.6,.1,720),paid=np.full((720,32),500000),
                        cash=np.column_stack(((orders.sum(1)*1e6).astype(int),np.full(720,58000000))))

    def test_clean_v11(self):
        d,y = scenario(self.data,1,'clean')
        np.testing.assert_array_equal(y,(self.data['cash'][:,0]-58000000)/1e6)
        x,a,b,c,s,v = conditional(d['size'],d['orders'],d['gross'][:,:12],RATIO)
        reference = previous_inputs((x[-20:],a[-20:],b[-20:],c[-20:],s,v[-20:]))
        for r,t in zip(reference,inputs(forecast(d,12)[-20:])):
            np.testing.assert_allclose(r,t,rtol=0,atol=1e-10)

    def test_no_current_feedback(self):
        d,_ = scenario(self.data,2,'shift')
        alt = {k:v.copy() for k,v in d.items()}
        for k in ('size','revision','cancel'):
            alt[k][523:] += .15
        for k in ('orders','gross'):
            alt[k][524:] = 0
        for fn in (signals,forecast):
            a,b = fn(d,32),fn(alt,32)
            np.testing.assert_array_equal(a[:524],b[:524])
            self.assertFalse(np.array_equal(a[524],b[524]))

    def test_hidden_amounts(self):
        d,_ = scenario(self.data,3,'severe')
        alt = {k:v.copy() for k,v in self.data.items()}
        alt['gross'][d['gross']==0] *= 5
        alt['orders'][:,:3][d['orders']==0] *= 3
        alt['orders'][:,3] += 10
        alt['paid'] *= 2
        changed,_ = scenario(alt,3,'severe')
        np.testing.assert_array_equal(forecast(d,32),forecast(changed,32))

    def test_window(self):
        np.testing.assert_array_equal(lagged(np.arange(6),2),[0,0,.5,1.5,2.5,3.5])

    def test_all_late(self):
        d,_ = scenario(self.data,4,'mild')
        d['gross'][:] = 0
        d['orders'][:] = 0
        params = forecast(d,32)
        self.assertTrue(np.isfinite(params).all())
        np.testing.assert_array_equal(params,forecast(d,12))

    def test_tail_guard(self):
        d,_ = scenario(self.data,5,'shift')
        v = inputs(forecast(d,32)[-240:])
        table = reserve(v,.75,1e-5)
        guard = table[:,1]
        self.assertTrue((guard>=table[:,0]).all())
        self.assertTrue(((guard==65)|(v[1][np.arange(240),guard]<=1e-5)).all())
        self.assertTrue((np.diff(v[1],axis=1)<=1e-12).all())

    def test_counter(self):
        y = np.zeros((2,240))
        y[0,[1,31,60,239]] = 5
        y[1,0] = 1
        table = np.zeros((480,30),int)
        actual = score(y,table,np.zeros((480,66)))
        self.assertEqual(actual['failed'],1)
        self.assertEqual(actual['regret'],metrics(table,y)['dev_regret'])

    def test_disjoint(self):
        f = load()
        self.assertTrue(set(f['development']).isdisjoint(range(121001,121021)))
        self.assertEqual(f['primary'],32)
        self.assertEqual(set(f['policies']),{'12','24','32'})
