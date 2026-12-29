"""Fresh benchmark and raw paths for the second, separately frozen experiment."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import sys
from v23.prepare import initialize,prepare

CONFIRM = range(232001,232201)

if __name__=='__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(5,mp_context=get_context('spawn'),initializer=initialize) as pool:
        for s in pool.map(prepare,[(folder,s) for s in CONFIRM]):
            print(s,flush=True)
