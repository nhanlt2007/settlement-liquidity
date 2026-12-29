"""Build a self-contained Vietnamese dashboard from the audited files."""
from pathlib import Path
import csv
import gzip
import json
import sys


def build(out):
    with (out/'summary.csv').open() as f:
        rows = list(csv.DictReader(f))
    meta = json.loads((out/'manifest.json').read_text())
    primary = meta['primary']
    start = meta['seeds'][0]
    windows = {}
    with gzip.open(out/'windows.csv.gz','rt') as f:
        reader = csv.reader(f)
        assert next(reader)[3:]==[f'start_{i}' for i in range(211)]
        for m,c,seed,*values in reader:
            assert len(values)==211 and all(len(v)==1 and v.isdecimal() for v in values)
            group = windows.setdefault(m+'_'+c,[])
            assert int(seed)==start+len(group)
            group.append(''.join(values))
    for r in rows:
        if r['case']=='pooled':
            continue
        a = windows[r['method']+'_'+r['case']]
        assert len(a)==240 and sum(v>'1' for s in a for v in s)==int(r['failed'])
    with (out/'regimes.csv').open() as f:
        regimes = list(csv.DictReader(f))
    with (out/'paired.csv').open() as f:
        paired = [r for r in csv.DictReader(f) if r['reference']=='MSE']
    data = json.dumps(dict(rows=rows,windows=windows,regimes=regimes,paired=paired),separators=(',',':'))
    html = Path(__file__).with_name('dashboard.html').read_text()
    (out/'comparison.html').write_text(html.replace('__DATA__',data).replace('__MAIN__',primary).replace(
        '__FIRST__',str(start)).replace('__LAST__',str(start+239)))


if __name__=='__main__':
    build(Path(sys.argv[1]))
