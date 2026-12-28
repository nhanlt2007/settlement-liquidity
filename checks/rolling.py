"""Post-hoc rolling guard replay on the frozen V2 shadow policy.

A guard changes reserve, never the V2 shadow forecast. Inputs are single-pass
chronological. For each scenario counters persist across all fold boundaries.
"""
import csv
import json
import math
from pathlib import Path
import statistics
import sys

root = Path(__file__).resolve().parents[1]


def replay(rows, cfg, mode):
    n = cfg["window"]
    limit = math.ceil(n*cfg["alpha"])-1
    previous = []
    residuals = []
    result = []
    for row in rows:
        point = float(row["point"])
        budget = cfg["budget_million"]
        step = cfg["step_million"]
        planned = float(row["reserve"])
        before = sum(previous)
        reserve = planned
        if before >= limit:
            if mode=="ROLL_MAX":
                reserve = budget
            elif mode=="ROLL":
                # Before enough out-of-sample errors arrive, use the V2 margin
                # as an estimate of the upper tail scale. Avoid any in-sample fit.
                margin = max(0.,float(row["upper"])-point)
                buffer = 2*margin if len(residuals)<30 else (
                    statistics.mean(residuals)+cfg["guard_sd"]*statistics.pstdev(residuals))
                reserve = min(budget,max(planned,math.ceil((point+buffer)/step)*step))
            else:
                raise ValueError(mode)
        # Outcome is available only after choosing the reserve.
        y = float(row["y"])
        oracle = float(row["oracle"])
        miss = int(y>reserve)
        cost = reserve*cfg["holding"]+max(0.,y-reserve)*cfg["shortage"]
        result.append(dict(case=row["case"],method=mode,day=row["day"],fold=row["fold"],
            y=y,point=point,shadow_reserve=planned,prior_misses=before,reserve=reserve,
            guard_active=int(reserve>planned),violated=miss,cost=cost,oracle=oracle,
            regret=(cost-oracle)/max(oracle,step*cfg["holding"])))
        previous = (previous+[miss])[-(n-1):] if n>1 else []
        residuals = (residuals+[y-point])[-cfg["calibration"]:]
    return result


def metrics(rows,cfg):
    n = cfg["window"]
    limit = cfg["alpha"]
    m = [int(r["violated"]) for r in rows]
    assert len(m)==cfg["test_days"]
    rolling = [sum(m[i:i+n]) for i in range(len(m)-n+1)]
    folds = rolling[::n]
    return dict(regret=statistics.mean(float(r["regret"]) for r in rows),
        cost=statistics.mean(float(r["cost"]) for r in rows),
        misses=sum(m),failed=sum(x/n>=limit for x in folds),counts=folds,
        rolling_failed=sum(x/n>=limit for x in rolling),rolling_total=len(rolling),
        rolling_max=max(rolling),guard_days=sum(int(r["guard_active"]) for r in rows))


def main(folder):
    summary=json.loads((folder/"summary.json").read_text())
    cfg=summary["meta"]["cfg"]
    with (folder/"decisions.csv").open() as f:
        data=list(csv.DictReader(f))
    out={}
    with (folder/"rolling.csv").open("w",newline="") as f:
        writer=None
        for case,record in summary["results"].items():
            out[case]={}
            for method in record["summary"]:
                rows=[r for r in data if r["case"]==case and r["method"]==method]
                assert [r["day"] for r in rows]==sorted(set(r["day"] for r in rows))
                stats=metrics(rows,cfg)
                assert stats["failed"]==record["summary"][method]["failed_windows"]
                out[case][method]=stats
                if method!="V2":
                    continue
                for mode in ("ROLL","ROLL_MAX"):
                    trace=replay(rows,cfg,mode)
                    if writer is None:
                        writer=csv.DictWriter(f,fieldnames=trace[0].keys())
                        writer.writeheader()
                    writer.writerows(trace)
                    out[case][mode]=metrics(trace,cfg)
    (folder/"rolling.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    for arg in sys.argv[1:]:
        main(Path(arg))
