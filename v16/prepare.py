"""Fresh paired paths. Use V14's original path generator and both MSE fits."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import sys
from v14.prepare import prepare, initialize

TEST = range(161001,161121)


def main(folder):
    folder.mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(4,mp_context=get_context('spawn'),initializer=initialize) as pool:
        for seed in pool.map(prepare,[(folder,s) for s in TEST]):
            print(seed,flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]))
