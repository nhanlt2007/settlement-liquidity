from pathlib import Path
import json
import numpy as np


def ratio(n,d):
    return float(n/d) if d else None


def diagnostic(rows):
    s, flag, truth, bad, abstain, auto, ms, injected, missing = np.array(rows).T
    tp = flag @ truth
    routed = flag*(1-abstain)
    routed_tp = routed @ truth
    # Risk of releasing a mismatch or an unverified claim. Group equal scores.
    error = np.maximum(truth,bad)
    order = np.argsort(s)
    ends = np.r_[np.flatnonzero(np.diff(s[order])),len(s)-1]
    coverage = (ends+1)/len(s)
    risk = np.cumsum(error[order])[ends]/(ends+1)
    aurc = np.diff(np.r_[0,coverage]) @ risk
    ix = np.unique(np.searchsorted(coverage,np.linspace(0,1,101)))
    return dict(n=len(s),injected=int(injected.sum()),precision=ratio(tp,flag.sum()),
        recall=ratio(tp,truth.sum()),
        review_precision=ratio(routed_tp,routed.sum()),review_recall=ratio(routed_tp,truth.sum()),
        review_f1=ratio(2*routed_tp,routed.sum()+truth.sum()),f1=ratio(2*tp,flag.sum()+truth.sum()),
        abstain=abstain.mean(),review=(1-auto-abstain).mean(),auto=auto.mean(),
        invalid_rejected=ratio(abstain@bad,bad.sum()),
        missing_rejected=ratio(abstain@missing,missing.sum()),
        abstain_precision=ratio(abstain@bad,abstain.sum()),
        auto_risk=ratio(auto@error,auto.sum()),aurc=aurc,
        p50=np.median(ms),p95=np.quantile(ms,.95),
        curve=np.column_stack([coverage[ix],risk[ix]]).tolist())


def blocks(n,cfg):
    rng = np.random.default_rng(cfg["seed"]+2)
    k = cfg["block"]
    starts = rng.integers(n,size=(cfg["bootstrap"],(n+k-1)//k))
    return ((starts[:,:,None]+np.arange(k))%n).reshape(len(starts),-1)[:,:n]


def interval(v,idx):
    return np.quantile(v[idx].mean(1),[.025,.975]).tolist()


def summarize(rows,idx):
    def col(k):
        return np.array([r[k] for r in rows],float)
    v, r, m = col("violated"),col("regret"),col("ms")
    cover = col("covered") if rows[0]["covered"] is not None else None
    return dict(n=len(rows),mean=r.mean(),p95=np.quantile(r,.95),
                tail=np.sort(r)[-int(np.ceil(len(r)*.05)):].mean(),
                regret_ci=interval(r,idx),violations=int(v.sum()),violation=v.mean(),
                violation_ci=interval(v,idx),coverage=cover.mean() if cover is not None else None,
                coverage_ci=interval(cover,idx) if cover is not None else None,
                infeasible=int(col("infeasible").sum()),cost=col("cost").mean(),
                shortage=col("shortage").mean(),p50_ms=np.median(m),p95_ms=np.quantile(m,.95))


def aggregate(rows,methods,cfg):
    idx,small = blocks(cfg["test_days"],cfg),blocks(cfg["window"],cfg)
    summary,windows,paired = {},{},{}
    for name in methods:
        series = sorted([r for r in rows if r["method"]==name],key=lambda r:r["day"])
        summary[name] = summarize(series,idx)
        windows[name] = [summarize(series[i:i+cfg["window"]],small)
                         for i in range(0,len(series),cfg["window"])]
        paired[name] = np.array([r["regret"] for r in series])
        summary[name]["failed_windows"] = int(sum(v["violation"]>=cfg["alpha"] for v in windows[name]))
        summary[name]["max_window"] = max(v["violation"] for v in windows[name])
        summary[name]["guard_days"] = sum(r["guard_active"] for r in series)
        summary[name]["bias"] = np.mean([r["point"]-r["y"] for r in series])
        summary[name]["rmse"] = np.sqrt(np.mean([(r["point"]-r["y"])**2 for r in series]))
        summary[name]["low_share"] = float(sum(r["regret"] for r in series if r["y"]<=5)/max(sum(paired[name]),1e-12))
    delta = {k:dict(mean=(paired["V2"]-v).mean(),ci=interval(paired["V2"]-v,idx))
             for k,v in paired.items() if k!="V2"}
    return dict(summary=summary,windows=windows,delta=delta)


def dashboard(out):
    data = (out/"summary.json").read_text()
    series = json.loads((out/"series.json").read_text())
    template = Path(__file__).with_name("template.html").read_text()
    body = template.replace("/*SUMMARY*/",data.replace("<","\\u003c")).replace(
        "/*SERIES*/",json.dumps(series,separators=(",",":")).replace("<","\\u003c"))
    (out/"dashboard.html").write_text(body)
