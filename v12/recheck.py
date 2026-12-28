"""Reconstruct inputs and decisions. Use a rolling convolution for the active guard."""
from pathlib import Path
import sys
import numpy as np
from v11.recheck import read,verify
from v12.data import CASES,source,scenario
from v12.policies import load,policies


def main(out):
    frozen = load()
    traces = {name:read(out/name) for name in CASES}
    count = 0
    for seed in range(121001,121021):
        print(seed,flush=True)
        data = source(seed)[3]
        for case in CASES:
            d,y = scenario(data,seed,case)
            models,_ = policies(d,frozen)
            for name,(table,point) in models.items():
                verify(traces[case][seed,name],table,point,y[-240:])
                count += len(table)
            for name in ('MSE','MSE_INFO','POINT_ACI'):
                np.testing.assert_array_equal(np.array(traces[case][seed,name])[:,0],y[-240:])
    print(count,'policy decisions reconstructed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
