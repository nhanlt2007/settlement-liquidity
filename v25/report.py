"""Create an offline report without external scripts or network requests."""
import csv
import gzip
import json
from pathlib import Path
import sys
from itertools import islice


def records(path):
    with path.open() as f:
        return list(csv.DictReader(f))


# Encode all 0..30 misses in a single base-36 character for the offline map.
DIGITS = '0123456789ABCDEFGHIJKLMNOPQRSTU'


def build(out):
    rows = records(out/'summary.csv')
    meta = json.loads((out/'manifest.json').read_text())
    start = meta['seeds'][0]
    windows = {}
    with gzip.open(out/'windows.csv.gz','rt') as f:
        reader = csv.reader(f)
        assert next(reader)[3:]==[f'start_{i}' for i in range(211)]
        for m,c,seed,*values in reader:
            assert len(values)==211 and all(v.isdecimal() and 0<=int(v)<=30 for v in values)
            group = windows.setdefault(m+'_'+c,[])
            assert int(seed)==start+len(group)
            group.append(''.join(DIGITS[int(v)] for v in values))
    for r in rows:
        if r['case']!='pooled':
            a = windows[r['method']+'_'+r['case']]
            assert len(a)==len(meta["seeds"]) and sum(v>'1' for s in a for v in s)==int(r['failed'])
    sample = {}
    methods = [r['method'] for r in rows if r['case']=='pooled']
    for case in meta['cases']:
        with gzip.open(out/case/'daily.csv.gz','rt') as f:
            reader = csv.DictReader(f)
            for m in methods:
                traces = list(islice(reader,240))
                assert all(r['method']==m and int(r['seed'])==start for r in traces)
                sample[m+'_'+case] = [[float(r[k]) for k in ('y','point','reserve')] for r in traces]
    paired = [r for r in records(out/'paired.csv') if r['reference']=='MSE']
    curves = records(out.parent/'risk_coverage.csv')
    evidence = records(out.parent/'reconciliation.csv')
    extra = {key:records(out/(key+'.csv')) for key in ('comparison','pareto','ablation','signals')}
    extra['gates'] = json.loads((out/'gates.json').read_text())
    data = json.dumps(dict(rows=rows,**extra,tails=records(out/'tails.csv'),
                           scores=records(out/'scores.csv'),windows=windows,paired=paired,sample=sample,
                           curves=curves,evidence=evidence),separators=(',',':'),allow_nan=False)
    html = Path(__file__).with_name('dashboard.html').read_text()
    (out/'comparison.html').write_text(html.replace('__DATA__',data).replace('__MAIN__',meta['primary'])
        .replace('__COUNT__',str(len(meta['seeds']))).replace('__REF__','V24_LEAN')
        .replace('__FIRST__',str(start)).replace('__LAST__',str(meta['seeds'][-1])))


if __name__=='__main__':
    build(Path(sys.argv[1]))
