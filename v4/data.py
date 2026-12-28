"""Generate development paths only. The test seed range is separate."""
from pathlib import Path
import sys
import numpy as np
from v3.paths import build,initialize

DEVELOPMENT=[*range(41001,41006),*range(42001,42006),*range(43001,43006),*range(44001,44011)]


def main(folder):
    folder.mkdir(exist_ok=True,parents=True)
    initialize()
    for seed in DEVELOPMENT:
        path=folder/f"dev{seed}.npz"
        if path.exists():
            continue
        print(seed,flush=True)
        _,size,cash,rows=build(seed)
        def get(m,k):
            return np.array([r[k] for r in rows if r['method']==m])
        np.savez(path,log_size=size,cash=cash,point=get('V2','point'),mse=get('MSE','regret'))


if __name__=='__main__':
    main(Path(sys.argv[1]))
