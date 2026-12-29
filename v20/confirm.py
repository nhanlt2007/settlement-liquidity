"""Independent confirmation cohort for a guarded V20 variant."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import sys

CONFIRM = range(202001,202241)


def guarded(frozen):
    """Keep HYBRID's whole top-up for the last five days in elevated noise."""
    models = frozen['models']
    cuts = models['V20']['cuts'].copy()
    for cell in range(len(cuts)):
        if cell//18==1 and (cell//9)%2==1:
            cuts[cell] = 0
    return dict(frozen,models={'V20':models['V20'],'V20G':dict(cuts=cuts)})


if __name__=='__main__':
    from v20.prepare import prepare,initialize
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(4,mp_context=get_context('spawn'),initializer=initialize) as pool:
        for s in pool.map(prepare,[(folder,s) for s in CONFIRM]):
            print(s,flush=True)
