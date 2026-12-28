"""Regenerate synthetic cash and the 42 frozen V11 policies without model training."""
import csv
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from v11.data import ROOT,sample
from v11.model import conditional,inputs,options,plan


def read(folder):
    paths = {}
    with gzip.open(folder/'daily.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            paths.setdefault((int(r['seed']),r['method']),[]).append(
                (float(r['y']),float(r['point']),int(r['q0']),int(r['q29']),int(r['reserve'])))
    return paths


def verify(trace,table,point,target):
    y,forecast,base,guard,action = np.array(trace).T
    np.testing.assert_array_equal(target,y)
    np.testing.assert_allclose(point,forecast,rtol=0,atol=1e-10)
    np.testing.assert_array_equal(table[:,0],base)
    np.testing.assert_array_equal(table[:,29],guard)
    # Any miss among the preceding 29 realized days activates protection.
    misses = np.r_[np.zeros(29),y>action]
    active = np.convolve(misses,np.ones(29),'valid')[:-1]>0
    np.testing.assert_array_equal(np.where(active,guard,base),action)


def main(out):
    original = read(out/'original')
    scheduled = read(out/'scheduled')
    frozen = json.loads((ROOT/'v11/results/frozen.json').read_text())
    for seed in range(111001,111021):
        print(seed,flush=True)
        _,cash,paid,_,_,features,orders,gross = sample(seed)
        y,z = [np.maximum(c[-240:,0]-c[-240:,1],0)/1e6 for c in (cash,paid)]
        for r in frozen['grid']:
            s,k = r['tranches'],r['bookings']
            x,a,b,c,noise,v = conditional(features[:,0],orders[:,:s],gross[:,:k],frozen['ratio'])
            values = inputs((x[480:],a[480:],b[480:],c[480:],noise,v[480:]))
            def build(config):
                return plan(values[0],*options(values,config['price']),config['weight'])
            table = build(r)
            verify(scheduled[seed,f'S{s}_K{k}'],table,values[2],z)
            if s==k==0:
                verify(original[seed,'HISTORY'],build(frozen['original']),values[2],y)
            if s==0 and k==24:
                verify(original[seed,'BOOK'],table,values[2],y)
    print('201600 V11 actions verified')


if __name__=='__main__':
    main(Path(sys.argv[1]))
