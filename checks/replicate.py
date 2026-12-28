"""Run new synthetic paths without changing model initialization."""
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import torch

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from ledger import generate, load, cash_target, replay
from policy import METHODS, evaluate
from report import aggregate


class Skip:
    def writerow(self,row):
        pass


def main():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    cfg = json.loads((root/"settings.json").read_text())
    names = ("FULL","MSE","V2","MSE2","ACI2","SAFE","HARD")
    output = Path(sys.argv[1]) if len(sys.argv)>1 else root/"replications.csv"
    with output.open("x",newline="") as f:
        out = csv.writer(f)
        out.writerow(["data_seed","model_seed","method","regret","cost","violations",
                      "failed_windows","max_window","coverage","guard_days","fold_misses"])
        for seed in range(41001,41006):
            print(seed,flush=True)
            with TemporaryDirectory() as tmp:
                db = Path(tmp)/"test.sqlite"
                generate(db,dict(cfg,seed=seed))
                days,cash,batches,labels = load(db)
            start = len(days)-cfg["test_days"]
            features,_ = replay(batches,labels,start,"base",cfg,Skip())
            y = cash_target(cash,start,"base")
            rows = evaluate("base",days,features,y,cfg)
            results = aggregate(rows,METHODS,cfg)
            for name in names:
                s=results["summary"][name]
                out.writerow([seed,cfg["seed"],name,s["mean"],s["cost"],s["violations"],
                    s["failed_windows"],s["max_window"],s["coverage"],s["guard_days"],
                    " ".join(str(w["violations"]) for w in results["windows"][name])])
            f.flush()


if __name__=="__main__":
    main()
