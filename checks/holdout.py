"""New paths for evaluating rolling policies after their development."""
import csv
from pathlib import Path
import sys

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from checks.replicate import Skip
from checks.rolling import metrics, replay as guard_replay
from ledger import generate, load, cash_target, replay
from policy import evaluate
from tempfile import TemporaryDirectory
import json
import torch


def main():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    cfg=json.loads((root/"settings.json").read_text())
    output = Path(sys.argv[1]) if len(sys.argv)>1 else root/"holdout.csv"
    with output.open("x",newline="") as f:
        writer=None
        for seed in range(42001,42006):
            print(seed,flush=True)
            with TemporaryDirectory() as tmp:
                db=Path(tmp)/"source.sqlite"
                generate(db,dict(cfg,seed=seed))
                days,cash,batches,labels=load(db)
            start=len(days)-cfg["test_days"]
            features,_=replay(batches,labels,start,"base",cfg,Skip())
            y=cash_target(cash,start,"base")
            rows=evaluate("base",days,features,y,cfg)
            for mode in ("FULL","MSE","MSE2","ACI2","V2","SAFE","HARD","ROLL","ROLL_MAX"):
                name="V2" if mode.startswith("ROLL") else mode
                part=[r for r in rows if r["method"]==name]
                if mode!=name:
                    part=guard_replay(part,cfg,mode)
                info=dict(data_seed=seed,method=mode,**metrics(part,cfg))
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=info.keys())
                    writer.writeheader()
                writer.writerow(info)
            f.flush()


if __name__=="__main__":
    main()
