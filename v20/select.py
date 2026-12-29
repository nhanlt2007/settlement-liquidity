"""Choose integer percentage reductions with a cap on extra model risk."""
import csv
import json
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import Bounds,LinearConstraint,milp
from v5.audit import write
from v20.cache import DEV,CASES
from v20.model import CELLS,REGIMES
from v20.search import CUTS


def coefficients(out):
    with (out/'grid.csv').open() as f:
        rows = list(csv.DictReader(f))
    with (out/'development.csv').open() as f:
        base = list(csv.DictReader(f))
    assert [r['case'] for r in base]==list(CASES)
    def array(k):
        return np.array([float(r[k]) for r in rows]).reshape(len(CASES),len(CUTS),CELLS)
    def delta(k):
        return np.array([float(r[k])-float(r['mse_'+k]) for r in base])
    assert np.all(array('cut')==CUTS[None,:,None])
    assert np.all(array('cell')==np.arange(CELLS))
    return (array('unsafe').sum(0)==0,array('days')[:,0].sum(0),
            array('saving'),array('regret_saving'),array('risk'),delta('cost'),delta('regret'))


def solve(data,budget,pool=1):
    safe,days,sc,sr,risk,dc,dr = data
    # Merge adjacent reserve bands only for the coarser control.
    def merge(a):
        return a.reshape(*a.shape[:-1],-1,pool).sum(-1)
    allowed = merge(safe)==pool
    allowed[1:,merge(days)<250] = False
    allowed[CUTS>35] = False
    # Eliminate duplicate cuts that round to the same actions.
    savings = merge(sc).sum(0)
    allowed[1:] &= np.diff(savings,axis=0)>1e-12
    cut,group = np.where(allowed)
    n = len(cut)
    benefit = merge(sc)[:,cut,group]
    normalized = merge(sr)[:,cut,group]*23
    extra = merge(risk-risk[:,0:1])[:,cut,group].sum(0)
    one = (np.arange(CELLS//pool)[:,None]==group).astype(float)
    # Epigraph of worst signed gap across both metrics and eight scenarios.
    obj = np.r_[-(benefit+normalized).mean(0)/2,1.]
    constraints = [
        LinearConstraint(np.column_stack((one,np.zeros(len(one)))),1,1),
        LinearConstraint(np.r_[extra,0.],0,budget),
        LinearConstraint(np.column_stack((np.vstack((benefit,normalized)),np.ones(16))),
                         np.r_[dc,23*dr],np.inf)]
    result = milp(obj,integrality=np.r_[np.ones(n),0],constraints=constraints,
                  bounds=Bounds(np.r_[np.zeros(n),-np.inf],np.r_[np.ones(n),np.inf]),
                  options=dict(mip_rel_gap=1e-7))
    if not result.success:
        raise RuntimeError(result.message)
    take = result.x[:n]>.5
    assert len(set(group[take]))==take.sum()==CELLS//pool
    selected = np.zeros(CELLS//pool,int)
    selected[group[take]] = cut[take]
    return np.repeat(selected,pool)


def choose(out):
    data = coefficients(out)
    safe,days,sc,sr,risk,dc,dr = data
    assert np.all(safe[0]) and np.all(safe[1:]<=safe[:-1])
    maximum = safe.sum(0)-1
    maximum[days==0] = 0
    models,table = {},[]
    for name,budget,pool in [('V20',1.5,1),('STRICT',.5,1),('RELAX',5.,1),('POOL',1.5,3),
                              ('LIMIT',None,1),('FLAT',None,1)]:
        if budget is not None:
            cuts = solve(data,budget,pool)
        elif name=='LIMIT':
            cuts = maximum
        else:
            cuts = np.full(CELLS,maximum[days>0].min())
        i = np.arange(CELLS)
        assert safe[cuts,i].all()
        extra = float((risk[:,cuts,i]-risk[:,0]).sum())
        assert budget is None or extra<=budget+1e-6
        models[name] = dict(cuts=cuts.tolist(),budget=budget,added_risk=extra,
                            dc=(dc-sc[:,cuts,i].sum(1)).tolist(),
                            dr=(dr-sr[:,cuts,i].sum(1)).tolist())
    # Deliberately permissive fixed cut for the economic stress comparison.
    models['ECON'] = dict(cuts=[60]*CELLS)
    for i in range(CELLS):
        table.append(dict(cell=i,regime=REGIMES[i//18],late=(i//9)%2,tail_band=(i//3)%3,
                          base_band=i%3,days=int(days[i]),**{k:v['cuts'][i] for k,v in models.items()}))
    write(out,'cuts',table)
    meta = dict(cases=CASES,development=DEV,states=CELLS,levels=len(CUTS),
                baseline_risk=float(risk[:,0].sum()),models=models)
    (out/'frozen.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    choose(Path(sys.argv[1]))
