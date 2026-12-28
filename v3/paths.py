"""Same ledger generator and benchmark code as study-v2. Never seed models from data."""
from pathlib import Path
import json
import tempfile

import numpy as np
import torch

from ledger import generate, load, cash_target, replay
from policy import evaluate
from checks.replicate import Skip

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "settings.json").read_text())


def initialize():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)


def build(seed):
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "input.sqlite"
        generate(db, dict(CFG, seed=seed))
        days, cash, batches, labels = load(db)
    start = len(days) - CFG["test_days"]
    features, _ = replay(batches, labels, start, "base", CFG, Skip())
    y = cash_target(cash, start, "base")
    rows = evaluate("base", days, features, y, CFG)
    # Geometric mean captures the typical order size without overweighting
    # a handful of very large payments. Use only batches closed before t.
    log_size = np.array([np.log([r[3]/1e6 for r in batch]).mean() for batch in batches])
    return days, log_size, cash/1e6, rows


if __name__=="__main__":
    import sys
    initialize()
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True)
    for seed in [*range(41001,41006), *range(42001,42006), *range(43001,43006)]:
        if (folder/f'dev{seed}.npz').exists():
            continue
        print(seed,flush=True)
        days,log_size,cash,rows=build(seed)
        get=lambda model,col: np.array([r[col] for r in rows if r["method"]==model])
        np.savez(folder/f"dev{seed}",log_size=log_size,cash=cash,
                 point=get("V2","point"),upper=get("V2","upper"),mse=get("MSE","regret"))
