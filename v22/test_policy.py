"""Calibration, policy separation, and temporal integrity."""
import unittest
import numpy as np
from v13.data import scenario,source
from v22.cache import FIT,DEV,TUNE
from v22.model import GROUP,PIVOT
from v22.model import adjust,load,predict,controllers,probes,risk_group
from v21.model import BASE
from v22.tail import metrics
from v22.validate import TEST


class Calibration(unittest.TestCase):
    def test_join_monotonic_and_bounded(self):
        p = np.tile([1.,.4,.051,PIVOT,.049,1e-4,1e-9,0.],(6,1))
        x = np.array([[0,0,0,0],[1,0,0,0],[0,1,0,1],[0,0,.5,0],
                      [0,0,0,.4],[0,0,0,1]])
        np.testing.assert_array_equal(risk_group(x),np.arange(len(GROUP)))
        for slopes in [[-.06]*6,[.18]*6,load()['slopes']]:
            q = adjust(p,x,slopes)
            self.assertTrue((np.diff(q,axis=1)<=0).all())
            np.testing.assert_array_equal(q[:,:4],p[:,:4])
            self.assertTrue((q[:,-1]==0).all())
        np.testing.assert_allclose(adjust(p,x,np.zeros(6)),p)

    def test_fixed_events_and_grid(self):
        p = np.array([[1.]*66,[.9,.02,.01]+[0.]*63])
        q,prob,hit = probes(p,np.array([66.,1.]))
        self.assertTrue((q[0]==65).all() and hit[0].all())
        self.assertEqual((q[1,0],prob[1,0],hit[1,0]),(1,.02,False))
        self.assertEqual(q[1,1],2)

    def test_proper_scores(self):
        totals = metrics(np.array([[.2],[.7]]),np.array([[False],[True]]))
        np.testing.assert_allclose(totals[:,0],[.9,1,.13,-np.log(.8*.7)])

    def test_policy_limits(self):
        for table,r in zip(controllers(),load()['models'].values(),strict=True):
            self.assertTrue((table[:,:,0]<len(BASE)).all())
            self.assertTrue((table[:,:,1:]>=len(BASE)).all())
            if 'limits' in r:
                self.assertTrue((table[:,:,1:]<=len(BASE)+np.array(r['limits'])[:,np.arange(29)//10]).all())

    def test_no_future_or_seed_overlap(self):
        self.assertEqual(len(set(DEV)),1550)
        self.assertEqual(DEV,load()['development'])
        self.assertFalse(set(FIT)&set(TUNE) or set(DEV)&set(TEST))
        d,y = scenario(source(FIT[0])[3],FIT[0],'joint')
        y = y[-240:].copy()
        before = list(predict(d,y))
        y[101:] = 99.
        for k,v in d.items():
            v[581+int(k in ('gross','orders')):] = 0.
        for a,b in zip(before,predict(d,y),strict=True):
            self.assertEqual(a[0],b[0])
            for x,z in zip(a[1:],b[1:],strict=True):
                np.testing.assert_allclose(x[:102],z[:102],rtol=0,atol=1e-10)

    def test_confirmation_separation_and_tail(self):
        from v22.guard import TEST as SECOND,pooled,guarded
        self.assertFalse(set(SECOND)&(set(DEV)|set(TEST)))
        d,y = scenario(source(FIT[-1])[3],FIT[-1],'mild')
        from v22.model import inputs
        p,x = inputs(d)
        raw = adjust(p,x,load()['slopes'])
        mid = pooled(p,x)
        self.assertTrue((mid>=np.minimum(p,raw)-1e-14).all())
        self.assertTrue((mid<=np.maximum(p,raw)+1e-14).all())
        before = list(guarded(d,y[-240:]))[-1]
        y[-80:] = 99.
        after = list(guarded(d,y[-240:]))[-1]
        np.testing.assert_array_equal(before[2][:161],after[2][:161])
