"""Independent reconciliation panel on preselected holdout ledgers."""
from pathlib import Path
import sys
import numpy as np
from ledger import replay
from v10.data import CFG
from v13.data import source
from v5.audit import write
from report import diagnostic


class Skip:
    def writerow(self,row):
        pass


def main(out):
    panel = [source(s)[1:3] for s in range(211001,211006)]
    rows,curves = [],[]
    for case in ('base','ocr1','ocr3','ocr5','number1','number3','number5'):
        groups = {True:[],False:[]}
        for seed,(batches,labels) in enumerate(panel,211001):
            _,diag = replay(batches,labels,480,case,dict(CFG,seed=seed),Skip())
            for gate in groups:
                groups[gate].extend(diag[gate])
        for gate,traces in groups.items():
            stats = diagnostic(traces)
            for coverage,risk in stats.pop('curve'):
                curves.append(dict(case=case,gated=int(gate),coverage=coverage,risk=risk))
            _,flag,truth,bad,abstain,auto,ms,_,missing = np.array(traces).T
            review = (1-abstain)*flag
            def confusion(pred):
                return dict(tp=int(pred@truth),fp=int(pred@(1-truth)),fn=int((1-pred)@truth),
                            tn=int((1-pred)@(1-truth)))
            stat = confusion(review)
            assert np.isclose(stats['review_f1'],2*stat['tp']/(2*stat['tp']+stat['fp']+stat['fn']))
            rows.append(dict(case=case,gated=int(gate),**stats,**{'review_'+k:v for k,v in stat.items()},
                             **confusion(flag),invalid=int(bad.sum()),missing=int(missing.sum()),
                             rejected=int(abstain.sum()),invalid_abstain=int(abstain@bad),
                             missing_abstain=int(abstain@missing)))
        print(case,flush=True)
    write(out,'reconciliation',rows)
    write(out,'risk_coverage',curves)


if __name__=='__main__':
    main(Path(sys.argv[1]))
