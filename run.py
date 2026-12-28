"""Run a complete local study in a fresh output folder."""
import argparse
import csv
import gzip
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess

import torch
from ledger import ROOT, SCENARIOS, generate, load, cash_target, replay
from policy import METHODS, evaluate
from report import aggregate, diagnostic, dashboard


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path,help="Read an existing input database in schema.sql format")
    parser.add_argument("--config",type=Path,default=ROOT/"settings.json")
    parser.add_argument("--out",type=Path,default=Path("run"))
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text())
    if (cfg["test_days"]%cfg["window"] or not 0<cfg["alpha"]<.5
        or cfg["calibration"]<100 or cfg["budget_million"]<=0 or cfg["step_million"]<=0
        or not 0<cfg["holding"]<cfg["shortage"]):
        raise ValueError("Invalid experimental settings")
    if not (0<cfg["after_miss"]<=cfg["initial_alpha"]<.5 and 0<=cfg["shrink"]<=1
            and cfg["window"]>0 and cfg["test_days"]>0 and cfg["spo_weight"]>=0):
        raise ValueError("Invalid risk settings")
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    out = args.out
    out.mkdir(parents=True,exist_ok=False)
    path = args.db or out/"demo.sqlite"
    if not args.db:
        generate(path,cfg)
    days,cash,batches,labels = load(path)
    start = len(days)-cfg["test_days"]
    if start-cfg["calibration"]<100:
        raise ValueError("Insufficient training history")
    revision = subprocess.run(["git","-C",str(ROOT),"rev-parse","HEAD"],
                              capture_output=True,text=True) if (ROOT/".git").exists() else None
    meta = dict(cfg=cfg,source="external" if args.db else "synthetic",
        days=len(days),records=len(labels),test_from=days[start],test_to=days[-1],
        data_sha256=digest(path),commit=revision.stdout.strip() if revision else None,
        files={p.name:digest(p) for p in sorted(ROOT.iterdir())
               if p.suffix in (".py",".html",".sql",".json",".txt",".sh")},
        runtime=platform.platform(),python=platform.python_version(),
        versions={n:importlib.metadata.version(n) for n in ("numpy","torch","lightgbm","evidroute","scipy")})
    results,series = {},{}
    with gzip.open(out/"audit.csv.gz","wt",newline="") as a, (out/"decisions.csv").open("w",newline="") as d:
        audit = csv.writer(a)
        audit.writerow("case id origin ref candidate_bps status reason delta_vnd injected mismatch invalid cause".split())
        for case in SCENARIOS:
            print(case,flush=True)
            f,diag = replay(batches,labels,start,case,cfg,audit)
            y = cash_target(cash,start,case)
            rows = evaluate(case,days,f,y,cfg)
            if case=="base":
                writer = csv.DictWriter(d,fieldnames=rows[0].keys())
                writer.writeheader()
            writer.writerows(rows)
            rec = aggregate(rows,METHODS,cfg)
            rec["gate"],rec["raw"] = diagnostic(diag[True]),diagnostic(diag[False])
            results[case] = rec
            series[case] = {name:[[r["day"],*[round(r[key],4) if r[key] is not None else None
                              for key in ["y","point","upper","reserve","cost","oracle"]]]
                              for r in rows if r["method"]==name] for name in METHODS}
    if not args.db:
        with gzip.open(out/"audit.csv.gz","rt") as f:
            for row in csv.DictReader(f):
                samples = results[row["case"]].setdefault("samples",{})
                samples.setdefault(row["reason"],[row[k] for k in ("id","origin","ref","status","reason","delta_vnd")])
    for file,obj in [("summary",dict(meta=meta,results=results)),("series",series)]:
        (out/(file+".json")).write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False))
    dashboard(out)
    print(out/"dashboard.html")


if __name__=="__main__":
    main()
