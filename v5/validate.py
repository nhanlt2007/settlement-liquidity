"""One locked evaluation per simulated path. Forecast first, then score."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from checks.replicate import Skip
from ledger import generate, load, replay, cash_target
from policy import evaluate, design, fit, allocate, grid, quantile
from v3.paths import initialize, CFG, ROOT
from v4.model import apply, decision_table, predictive, curves as previous, inputs
from v5.forecast import distribution, curves
from v5.select import SCENARIOS, schedule, actions

TEST = range(51001, 51011)
FROZEN = ROOT/'v5/results/frozen.json'
V4 = json.loads((ROOT/'v4/results/frozen.json').read_text())


def fixed(q):
    return np.repeat(np.asarray(q, dtype=int)[:, None], 6, axis=1)


def aci(x, y, forecast=None):
    """Original MSE and ACI schedule, also usable with a supplied causal point."""
    points, amounts = [], []
    for t in range(480, 720, 30):
        end = t-120
        if forecast is None:
            infer = fit(x, y, end, 'mse', CFG)
            calibration = infer(x[end:t])
        else:
            calibration = forecast[end:t]
        scores = np.maximum(0, y[end:t]-calibration).tolist()
        alpha = CFG['alpha']
        for j in range(t, t+30):
            p = float(infer(x[j:j+1])[0] if forecast is None else forecast[j])
            upper = p+quantile(scores, alpha)
            points.append(p)
            amounts.append(allocate(p, upper, grid(CFG), CFG))
            scores = scores[1:]+[max(0., y[j]-p)]
            alpha = float(np.clip(alpha+CFG['gamma']*(CFG['alpha']-int(y[j]>upper)), .01, .5))
    return np.array(points), fixed(amounts)


def simulate(seed, frozen):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)/'ledger.sqlite'
        generate(path, dict(CFG, seed=seed))
        days, cash, batches, labels = load(path)
    features, _ = replay(batches, labels, 480, 'base', CFG, Skip())
    size = np.array([np.log([r[3]/1e6 for r in b]).mean() for b in batches])
    raw = cash/1e6
    target = cash_target(cash, 480, 'base')
    original = evaluate('base', days, features, target, CFG)
    for case, lag in SCENARIOS.items():
        shifted, _ = schedule(raw, lag)
        known = np.r_[0., lag*raw[:-1, 1]]
        y = np.round(np.maximum(0, shifted[:, 0]-shifted[:, 1]), 8)
        x = design(features[True], y, days)
        models = {'MSE': aci(x, y), 'MSE_INFO': aci(np.column_stack([x, known, inputs(size)[:, 3:]]), y)}
        if not lag:
            assert np.array_equal(y, target)
            for name in ('MSE', 'MSE2', 'V2'):
                trace = [r for r in original if r['method']==name]
                p = np.array([r['point'] for r in trace])
                table = fixed([r['reserve'] for r in trace])
                if name == 'MSE':
                    assert np.array_equal(table, models[name][1]) and np.array_equal(p, models[name][0])
                models[name] = p, table
            v = V4['models']['V4']
            args = (size, p, V4['prior'], v['weight'])
            out, mu = predictive(*args)
            center = np.maximum(0, out-np.exp(mu+.5*V4['prior']['log_sd']**2))
            models['V4'] = center, decision_table(*previous(*args), v)
        cache = {}
        for name, params in frozen['models'][case].items():
            mix = params['mix']
            if mix not in cache:
                a,b,c,s = distribution(size, frozen['parameters'], mix, raw[:, 1], lag)
                cache[mix] = curves(a[360:], b[360:], c[360:], s)
            loss, prob, mean = cache[mix]
            point = mean[-240:]
            base, high = actions(loss[-240:], prob[-240:], point, params)
            models[name] = point, np.column_stack([base]+[high]*5)
            if name == 'V5':
                models['POINT_ACI'] = aci(x, y, np.r_[np.zeros(360), mean])
                models['BASE'] = point, fixed(base)
                if not lag:
                    guard = np.maximum(base[:, None], models['V4'][1][:, 1:])
                    models['V4_GUARD'] = point, np.column_stack([base, guard])
        oracle = (grid(CFG)+12*np.maximum(0, y[480:, None]-grid(CFG))).min(1)
        for name, (point, plan) in models.items():
            for i, (q, state, extra) in enumerate(apply(plan, y[480:])):
                j = i+480
                cost = q+12*max(0., y[j]-q)
                yield dict(scenario=case, seed=seed, method=name, day=days[j], origin=days[j-1],
                    known=known[j], point=point[i], remaining=state, reserve=q, extra=extra,
                    **{f'q{k}':int(v) for k,v in enumerate(plan[i])}, y=y[j], violated=int(y[j]>q),
                    cost=cost, oracle=oracle[i], regret=(cost-oracle[i])/max(1, oracle[i]))


def main(out):
    initialize()
    assert (CFG['alpha'],CFG['window'],CFG['budget_million'],CFG['holding'],CFG['shortage'],
            CFG['step_million'],CFG['test_days'],CFG['days'],CFG['calibration'])==(.05,30,65,1,12,1,240,720,120)
    frozen = json.loads(FROZEN.read_text())
    assert set(TEST).isdisjoint(frozen['development'])
    out.mkdir(parents=True, exist_ok=False)
    paths = ['ledger.py','schema.sql','policy.py','adaptive.py','settings.json','checks/replicate.py',
             'v3/paths.py','v4/model.py','v4/select.py','v4/results/frozen.json',
             'v5/forecast.py','v5/select.py','v5/validate.py','v5/results/frozen.json','v5/PROTOCOL.md']
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() if (ROOT/'.git').exists() else None
    meta = dict(source='synthetic',seeds=list(TEST),commit=commit,cfg=CFG,scenarios=SCENARIOS,
                sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(out/'daily.csv.gz','wt',newline='') as f:
        writer = None
        for seed in TEST:
            print(seed,flush=True)
            for row in simulate(seed, frozen):
                if writer is None:
                    writer = csv.DictWriter(f,list(row),lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)


if __name__=='__main__':
    main(Path(sys.argv[1]))
