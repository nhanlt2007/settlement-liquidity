"""Replay from regenerated sources, without reading the preparation cache."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from v11.recheck import read, verify
from v13.data import CASES, source, scenario
from v15.model import load, policies


def regenerate(seed):
    data = source(seed)[3]
    frozen = load()
    rebuilt = {}
    for case in CASES:
        d,y = scenario(data,seed,case)
        rebuilt[case] = (y[-240:],policies(d,frozen))
    return rebuilt


def main(out):
    traces = {case:read(out/case) for case in CASES}
    count = 0
    seeds = range(151001,151101)
    with ProcessPoolExecutor(3) as pool:
        for seed,paths in zip(seeds,pool.map(regenerate,seeds),strict=True):
            for case,(y,models) in paths.items():
                for name,(table,point) in models.items():
                    verify(traces[case][seed,name],table,point,y)
                    count += len(table)
                for name in ('MSE','MSE_INFO'):
                    np.testing.assert_array_equal(np.array(traces[case][seed,name])[:,0],y)
            print(seed,flush=True)
    assert count==1152000
    print(count,'policy decisions reconstructed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
