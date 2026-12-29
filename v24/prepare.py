"""Generate new paths and fit both benchmarks with unchanged V23 settings."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import sys
from v24.cohort import TEST

if __name__=='__main__':
    from v23.prepare import initialize,prepare
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(5,mp_context=get_context('spawn'),initializer=initialize) as pool:
        for seed in pool.map(prepare,[(folder,s) for s in TEST]):
            print(seed,flush=True)
