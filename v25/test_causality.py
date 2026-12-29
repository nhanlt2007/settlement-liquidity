"""Unit and integration checks use retired paths only."""
import unittest
import numpy as np
from v13.data import source,scenario
from v23.forecast import inputs
from v23.model import predict as v23
from v24.model import predict as v24
from v25.cohort import FIT,TUNE,TEST
from v25.signals import Events,simulate_events,features,context,GROUPS
from v25.forecast import adjust
from v25.model import anchor,at,plans,score,load,predict


class Signals(unittest.TestCase):
    def test_caps_and_shapes(self):
        for k,s in [(13,3),(12,4),(11,3),(12,2)]:
            with self.assertRaises(ValueError):
                simulate_events(np.ones((5,k)),np.ones((5,s)),1)
        event = simulate_events(np.ones((5,12)),np.ones((5,3)),1)
        self.assertEqual(event.order_time.shape,(5,12))
        self.assertEqual(event.outlay_time.shape,(5,3))

    def test_cutoff_and_unconfirmed(self):
        d = dict(size=np.ones(2),gross=np.ones((2,12)),orders=np.ones((2,3)),
                 cancel=np.zeros(2),revision=np.zeros(2))
        a,b = np.full((2,12),-200.),np.full((2,3),-120.)
        a[0,0] = 1
        b[0,0] = 1
        d['gross'][0,1] = 0
        ok = np.ones_like(b,bool)
        ok[0,1] = False
        before = features(d,Events(a,b,ok))
        np.testing.assert_allclose(before[0],[1,10/12,1/3])
        a[0,0],b[0,0] = 200,500
        np.testing.assert_array_equal(before,features(d,Events(a,b,ok)))

    def test_streams_are_prefix_stable(self):
        g,o = np.ones((720,12)),np.ones((720,3))
        for a,b in zip(vars(simulate_events(g,o,4)).values(),
                       vars(simulate_events(g[:500],o[:500],4)).values()):
            np.testing.assert_array_equal(a[:500],b)

    def test_decision_thresholds(self):
        p = np.tile(np.exp(-np.arange(66)/3),(3,1))
        levels = np.tile(np.arange(20,37),(3,1))
        q = np.array([15,15,6])
        base,high,good,cap = plans(q,levels,p,np.array([.95,.25,.2]),.025,2e-5,.8,1)
        self.assertEqual(list(base[:2]),[14,15])
        self.assertGreater(base[2],q[2])
        self.assertTrue((at(p,q)[base>q]>.025).all())
        self.assertTrue((at(p,base)[high>base]>cap[high>base]).all())
        self.assertTrue(np.isin(high,levels).all())

    def test_ablations_remove_both_channels(self):
        z = np.random.default_rng(8).random((100,3))
        p = np.tile(np.linspace(1,0,66),(100,1))
        f = load()['fit']
        for i,name in enumerate(GROUPS):
            other = z.copy()
            other[:,i] = 1-z[:,i]
            a = adjust(p,z,f,name)
            np.testing.assert_array_equal(a,adjust(p,other,f,name))
            np.testing.assert_array_equal(score(z,f,name),score(other,f,name))
            self.assertTrue((np.diff(a,axis=1)<=0).all())

    def test_splits(self):
        self.assertFalse(set(FIT)&set(TUNE))
        self.assertFalse(set(TEST)&set(load()['development']))
        self.assertEqual(len(TEST),400)


class EndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = source(FIT[0])[3]

    def test_no_lookahead(self):
        d,y = scenario(self.data,FIT[0],'shift')
        t = 98
        i = 480+t
        def run():
            z = context(d,FIT[0])
            law = adjust(inputs(d)[0],z,load()['fit'])
            rows = list(predict(d,y[-240:],z))
            return z,law,np.array([row[1:] for row in rows])
        original = run()
        for key,a in d.items():
            a[i+int(key in ('gross','orders')):] = 0
        y[i:] = 100
        altered = run()
        for a,b in zip(original,altered):
            if a.ndim==2:
                np.testing.assert_array_equal(a[:t+1],b[:t+1])
            else:
                np.testing.assert_array_equal(a[...,:t+1],b[...,:t+1])

    def test_benchmarks_and_slots(self):
        d,y = scenario(self.data,FIT[0],'joint')
        y = y[-240:]
        z = context(d,FIT[0])
        methods = {r[0]:r[1:] for r in predict(d,y,z)}
        for original,name,key in [(v23,'V23','V23'),(v24,'LEAN','V24_LEAN')]:
            row = next(r for r in original(d,y) if r[0]==name)
            np.testing.assert_array_equal(methods[key],row[1:])
        base,levels,*_ = anchor(*inputs(d))
        self.assertEqual(levels.shape,(240,17))
        np.testing.assert_array_equal(base,methods['V24_LEAN'][0])
        q = methods['V25'][1]
        n = methods['V25'][2]
        self.assertTrue(((q[:,None]==levels).any(1)|(q==methods['V25'][0]))[n>0].all())
        for key in ('gross','orders'):
            extra = dict(d)
            extra[key] = np.column_stack((d[key],np.ones(len(d[key]))))
            with self.assertRaises(ValueError):
                list(predict(extra,y,z))

    def test_no_feed_on_outage(self):
        d,_ = scenario(self.data,FIT[0],'outage')
        z = context(d,FIT[0])
        mask = (d['gross'][-240:]==0).all(1)&(d['orders'][-240:]==0).all(1)
        self.assertGreaterEqual(mask.sum(),15)
        self.assertTrue((z[mask,1:]==0).all())
