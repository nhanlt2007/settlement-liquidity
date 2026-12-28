"""Independent consistency checks. Run from anywhere with Python 3.10+."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys
from collections import Counter,defaultdict
from datetime import date,timedelta

root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1]) if len(sys.argv)>1 else root/"confirmation"
doc=json.loads((out/"summary.json").read_text())
meta=doc["meta"]
cfg=meta["cfg"]
for name,sha in meta["files"].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha,name
if (out/"demo.sqlite").exists():
    assert hashlib.sha256((out/"demo.sqlite").read_bytes()).hexdigest()==meta["data_sha256"]
series=json.loads((out/"series.json").read_text())
seen=defaultdict(list)
def close(a,b):
    assert math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-8),(a,b)
with (out/"decisions.csv").open() as f:
    for r in csv.DictReader(f):
        key=(r["case"],r["method"])
        pos=len(seen[key])
        day=date.fromisoformat(r["day"])
        assert date.fromisoformat(r["train_last"])<date.fromisoformat(r["cal_first"])<=date.fromisoformat(r["origin"])<day
        assert day==date.fromisoformat(meta["test_from"])+timedelta(pos)
        y,res,work,cost,best,regret=map(float,[r[i] for i in ("y","reserve","working","cost","oracle","regret")])
        close(work+res,cfg["budget_million"])
        assert min(res,work,regret)>=0
        assert int(r["violated"])==int(y>res)
        past=len(seen[key])%cfg["window"]
        assert int(r["fold"])==1+pos//cfg["window"]
        assert day-date.fromisoformat(r["cal_first"])==timedelta(days=cfg["calibration"]+past)
        missed=sum(v[1] for v in seen[key][-past:]) if past else 0
        assert int(r["misses_before"])==missed
        if r["method"]=="HARD" and missed>=math.ceil(cfg["window"]*cfg["alpha"])-1:
            assert res==cfg["budget_million"]
        if r["upper"]:
            upper=float(r["upper"])
            assert int(r["covered"])==int(y<=upper)
            assert int(r["infeasible"])==int(upper>cfg["budget_million"])
            assert res>=min(upper,cfg["budget_million"])
        def loss(q):
            return cfg["holding"]*q+cfg["shortage"]*max(y-q,0)
        step=cfg["step_million"]
        budget=cfg["budget_million"]
        close(cost,loss(res))
        close(best,min(loss(min(budget,j*step)) for j in range(math.ceil(budget/step)+1)))
        close(regret,(cost-best)/max(best,cfg["holding"]*step))
        item=series[key[0]][key[1]][pos]
        assert item[0]==r["day"]
        for val,c in zip(item[1:], ("y","point","upper","reserve","cost","oracle"),strict=True):
            if not r[c]:
                assert val is None
            else:
                # The embedded plot has 4 decimals; compare to the original value
                # within half one display unit, including exact halfway ties.
                assert abs(float(r[c])-val) <= 0.00005000001
        seen[key].append((regret,int(r["violated"])))
counts=defaultdict(Counter)
with gzip.open(out/"audit.csv.gz","rt") as f:
    for r in csv.DictReader(f):
        if r["status"]=="AUTO":
            assert abs(int(r["delta_vnd"]))<=cfg["tolerance_vnd"] and r["reason"]=="valid"
        counts[r["case"]][r["status"]]+=1
for case,data in doc["results"].items():
    c=counts[case]
    assert c.total()==data["gate"]["n"]
    for key in ("AUTO","ABSTAIN","REVIEW"):
        close(c[key]/c.total(),data["gate"][key.lower()])
    for method,v in data["summary"].items():
        rows=seen[case,method]
        assert len(rows)==cfg["test_days"]
        close(statistics.mean(a for a,b in rows),v["mean"])
        assert sum(b for a,b in rows)==v["violations"]
        wins=data["windows"][method]
        assert len(wins)*cfg["window"]==len(rows)
        failed=0
        for i,win in enumerate(wins):
            part=rows[i*cfg["window"]:(i+1)*cfg["window"]]
            observed=sum(b for a,b in part)
            assert observed==win["violations"]
            close(observed/len(part),win["violation"])
            close(statistics.mean(a for a,b in part),win["mean"])
            failed+=int(observed/len(part)>=cfg["alpha"])
        assert failed==v["failed_windows"]
        if method!="V2":
            close(data["summary"]["V2"]["mean"]-v["mean"],data["delta"][method]["mean"])
assert len(seen)==sum(len(data["summary"]) for data in doc["results"].values())
print(sum(map(len,seen.values())),"decisions,",sum(c.total() for c in counts.values()),"audit rows verified.")
