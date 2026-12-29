"""Generate independent paths and paired benchmarks without fitting the new policy."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import sys
import numpy as np
from ledger import replay
from checks.replicate import Skip
from v3.paths import initialize, CFG
from v11.benchmark import mse
from v13.data import CASES, source, scenario
from v13.model import features

TEST = range(141001, 141051)


def prepare(args):
    folder, seed = args
    days, batches, labels, data = source(seed)
    verified = replay(batches, labels, 480, 'base', CFG, Skip())[0][True]
    cache = {}
    for case in CASES:
        d, y = scenario(data, seed, case)
        key = y.tobytes()
        if key not in cache:
            cache[key] = mse(days, verified, y)
        data['MSE_'+case] = cache[key]
        data['MSE_INFO_'+case] = mse(days, verified, y, features(d))
    np.savez(folder/f'path{seed}.npz', days=np.array(days,dtype=str), **data)
    return seed


def main(folder):
    folder.mkdir(parents=True, exist_ok=False)
    with ProcessPoolExecutor(3, mp_context=get_context('spawn'), initializer=initialize) as pool:
        for seed in pool.map(prepare, [(folder,s) for s in TEST]):
            print(seed, flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
