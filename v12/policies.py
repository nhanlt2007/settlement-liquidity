"""Frozen alternatives evaluated without access to the future cash path."""
import json
import numpy as np
from v12.data import ROOT
from v12.model import V11,forecast,inputs,reserve

FROZEN = ROOT/'v12/results/frozen.json'


def policies(d,frozen):
    methods = {}
    for k in (12,24,32):
        r = frozen['policies'][str(k)]
        v = inputs(forecast(d,k)[360:])
        values = tuple(x[-240:] for x in v)
        table = reserve(values,r['weight'],r['tail'])
        methods['V12' if k==32 else f'K{k}'] = table,values[2]
        if k==32:
            methods['NO_TAIL'] = reserve(values,r['weight'],0),values[2]
            point = np.r_[np.zeros(360),v[2]]
    for k,name in [(12,'V11'),(32,'STATIC')]:
        # V11 can process the delivered subset by changing k and s each day.
        # Keep its original weight and price fixed for the K12 comparison.
        r = V11['primary'] if k==12 else frozen['policies']['32']
        values = inputs(forecast(d,k,adapt=False)[480:])
        methods[name] = reserve(values,r['weight'],0 if k==12 else r['tail']),values[2]
    return methods,point


def load():
    return json.loads(FROZEN.read_text())
