"""ECON with a weighted expected cost term and independent guard price."""
import json
import numpy as np
from v13.data import ROOT
from v13.model import params, inputs, pricing, context

FROZEN = ROOT/'v14/results/frozen.json'


def load():
    return json.loads(FROZEN.read_text())


def objectives(curves):
    loss, p, mean, _ = curves
    # Integral of survival from zero to q, on the original million-unit grid.
    area = np.cumsum((p[:, :-1]+p[:, 1:])*.5, axis=1)
    cost = np.arange(66)+12*(mean[:, None]-np.column_stack((np.zeros(len(p)), area)))
    return loss, cost/20


def mix(pair, alpha):
    return pair[0]*(1-alpha)+pair[1]*alpha


def policies(d, frozen):
    ctx = context(d)[-240:]
    models = frozen['models']
    curves = {r:inputs(params(d,r)[-240:]) for r in {1.,*(v['ratio'] for v in models.values())}}
    obj = {r:objectives(c) for r,c in curves.items()}
    prices = {r:pricing(c,ctx) for r,c in curves.items()}
    methods = {}
    for name, spec in models.items():
        r = spec['ratio']
        penalty, addon = prices[r]
        low = (mix(obj[r],spec['alpha'])+spec['weight']*penalty).argmin(1)
        guard = (obj[1.][0]+spec['price']*curves[1.][1]).argmin(1)
        if spec.get('tail'):
            guard = np.minimum(65,(curves[1.][1]>spec['tail']).sum(1))
        high = np.maximum(low,np.minimum(65,guard+int(spec['buffer'])*addon))
        methods[name] = np.column_stack((low,np.repeat(high[:,None],29,axis=1))),curves[r][2]
    return methods
