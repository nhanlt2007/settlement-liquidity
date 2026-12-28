"""SPO+ over a simplex of reserve options. No differentiation through calibration."""
import math
from datetime import date
from time import perf_counter_ns

import lightgbm as lgb
import numpy as np
import torch
from torch import nn
from adaptive import compact, compact_fit, bound, guard

NEW = {
    "V2": (True, "ridge_spo", True),
    "MSE2": (True, "ridge_mse", True),
    "ACI2": (True, "ridge_spo", True),
    "SAFE": (True, "ridge_spo", True),
    "HARD": (True, "ridge_spo", True),
}
METHODS = {
    **NEW,
    "B1": (False, "lgb", False),
    "B2": (False, "mse", True),
    "MSE": (True, "mse", True),
    "SPO": (True, "spo", False),
    "FULL": (True, "spo", True),
    "RAW": (False, "spo", True),
}


def design(features, targets, days):
    # Row j predicts target j at the close of j-1. Skip first seven rows.
    x = np.zeros((len(days),12))
    for j in range(7,len(days)):
        phase = 2*math.pi*date.fromisoformat(days[j]).weekday()/7
        past = targets[j-7:j]
        x[j] = [*features[j-1], features[j-7,0], past[-1], past[0],
                past.mean(),past.std(),math.sin(phase),math.cos(phase)]
    return x


def grid(cfg):
    b = cfg["budget_million"]
    return np.append(np.arange(0.,b,cfg["step_million"]),b)


def costs(y,q,cfg):
    return cfg["holding"]*q + cfg["shortage"]*np.maximum(y-q,0.)


def spo_plus(pred, y, q, cfg):
    def vector(v):
        return cfg["holding"]*q + cfg["shortage"]*torch.relu(v[:,None]-q)
    c, chat = vector(y),vector(pred)
    reflected = 2*chat-c
    # argmin is a vertex of the fixed simplex. Gather supplies a valid
    # subgradient 2*(w(c)-w(2*chat-c)) with deterministic tie breaking.
    def pick(index):
        return reflected.gather(1,index[:,None]).squeeze(1)
    return pick(c.argmin(1))-pick(reflected.argmin(1))


def fit(x, y, end, model, cfg):
    tr = slice(7,end)
    if model=="lgb":
        data = lgb.Dataset(x[tr],label=y[tr])
        m = lgb.train(dict(objective="regression",learning_rate=.05,num_leaves=9,
                           min_data_in_leaf=15,num_threads=1,seed=cfg["seed"],
                           deterministic=True,force_col_wise=True,verbosity=-1),data,60)
        return lambda rows: np.maximum(m.predict(rows,num_threads=1),0)
    torch.manual_seed(cfg["seed"])
    z = (x-x[tr].mean(0))/np.maximum(x[tr].std(0),.001)
    a = torch.tensor(np.clip(z,-8,8),dtype=torch.float32)
    b = torch.tensor(y[tr],dtype=torch.float32)
    q = torch.tensor(grid(cfg),dtype=torch.float32)
    scale = b.std().clamp_min(1.)
    network = nn.Sequential(nn.Linear(a.shape[1],16),nn.Tanh(),nn.Linear(16,1))
    opt = torch.optim.AdamW(network.parameters(),lr=.012)
    for epoch in range(cfg["epochs"]):
        prediction = b.mean()+scale*network(a[tr]).flatten()
        mse = (((prediction-b)/scale)**2).mean()
        loss = mse
        if model=="spo" and epoch>=cfg["epochs"]//3:
            loss = cfg["anchor"]*mse + spo_plus(prediction,b,q,cfg).mean()/(scale*cfg["shortage"])
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(network.parameters(),2.)
        opt.step()

    @torch.no_grad()
    def infer(rows):
        v = torch.tensor(np.clip((rows-xmean)/xstd,-8,8),dtype=torch.float32)
        return (b.mean()+scale*network(v).flatten()).clamp_min(0).numpy().astype(float)
    xmean, xstd = x[tr].mean(0),np.maximum(x[tr].std(0),.001)
    return infer


def quantile(scores, alpha):
    rank = math.ceil((len(scores)+1)*(1-alpha))
    if rank>len(scores):
        return math.inf
    return float(np.partition(scores,rank-1)[rank-1])


def allocate(point, upper, q, cfg):
    # Lexicographic fallback: smallest bound slack, then lowest predicted cost.
    allowed = q >= min(upper,q[-1])
    index = np.argmin(np.where(allowed,costs(point,q,cfg),np.inf))
    return q[index]


def evaluate(case,days,features,y,cfg):
    q = grid(cfg)
    start = len(days)-cfg["test_days"]
    ncal, win = cfg["calibration"],cfg["window"]
    x = {k:design(v,y,days) for k,v in features.items()}
    reduced = compact(features[True],days)
    result = []
    for fold,t in enumerate(range(start,len(days),win),1):
        end = t-ncal
        models = {}
        for method,(gate,loss,aci) in METHODS.items():
            key = gate,loss
            small = method in NEW
            hybrid = small and method!="ACI2"
            rows = reduced if small else x[gate]
            if small and key not in models:
                weight = cfg["spo_weight"] if loss=="ridge_spo" else 0.
                models[key] = compact_fit(rows,y,end,q,cfg,spo_plus,weight)
            if key not in models:
                models[key] = fit(x[gate],y,end,loss,cfg)
            infer = models[key]
            errors = (y[end:t]-infer(rows[end:t])).tolist()
            scores = np.maximum(0,errors).tolist()
            misses = 0
            mode = {"HARD":"hard","SAFE":"prudent"}.get(method,"none")
            alpha = cfg["initial_alpha"] if hybrid else cfg["alpha"]
            for j in range(t,t+win):
                tic = perf_counter_ns()
                point = float(infer(rows[j:j+1])[0])
                effective = alpha
                if hybrid:
                    upper,effective = bound(point,errors,alpha,j-t,misses,cfg,quantile)
                    floor = guard(upper,point,errors,misses,cfg,mode)
                else:
                    upper = point+quantile(scores,alpha) if aci else 0.
                    floor = upper
                reserve = float(allocate(point,floor,q,cfg))
                elapsed = (perf_counter_ns()-tic)/1e6
                actual = y[j]
                cost = float(costs(actual,reserve,cfg))
                best = float(costs(actual,q,cfg).min())
                covered = int(actual<=upper) if aci else None
                result.append(dict(case=case,method=method,fold=fold,day=days[j],
                    train_last=days[end-1],cal_first=days[end],origin=days[j-1],
                    y=actual,point=point,alpha=alpha if aci else None,
                    effective_alpha=effective if aci else None,misses_before=misses,
                    floor=floor,guard_active=int(floor>upper),upper=upper if aci else None,reserve=reserve,working=q[-1]-reserve,
                    infeasible=int(upper>q[-1]),covered=covered,violated=int(actual>reserve),
                    shortage=max(0.,actual-reserve),cost=cost,oracle=best,
                    regret=(cost-best)/max(best,cfg["holding"]*cfg["step_million"]),
                    ms=elapsed))
                misses += int(actual>reserve)
                if aci:
                    errors = errors[1:]+[actual-point]
                    scores = scores[1:]+[max(0.,actual-point)]
                    alpha = float(np.clip(alpha+cfg["gamma"]*((cfg["initial_alpha"] if hybrid else cfg["alpha"])-(1-covered)),.01,.5))
    return result
