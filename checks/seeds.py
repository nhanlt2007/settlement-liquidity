"""Robustness to model initialization only. Freeze all inputs and dates."""
from pathlib import Path
import sys, csv, json
import torch

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from ledger import load, cash_target, replay
from policy import METHODS, evaluate
from report import aggregate

class Skip:
    def writerow(self,row):
        pass

def main():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    cfg = json.loads((root/"settings.json").read_text())
    days,cash,batches,labels = load(root/"demo"/"demo.sqlite")
    start = len(days)-cfg["test_days"]
    f,_ = replay(batches,labels,start,"base",cfg,Skip())
    y = cash_target(cash,start,"base")
    out = csv.writer(sys.stdout)
    out.writerow(["seed","method","mean_regret","violations","coverage","mean_cost"])
    for seed in range(cfg["seed"],cfg["seed"]+5):
        cfg["seed"]=seed
        results = aggregate(evaluate("base",days,f,y,cfg),METHODS,cfg)
        for k in ("MSE","FULL","RAW","B2"):
            s=results["summary"][k]
            out.writerow([seed,k,s["mean"],s["violations"],s["coverage"],s["cost"]])

if __name__=="__main__":
    main()
