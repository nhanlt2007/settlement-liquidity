"""Build a self-contained Vietnamese dashboard from the audited files."""
from pathlib import Path
import csv
import gzip
import json
import sys


def build(out):
    with (out/'summary.csv').open() as f:
        rows = list(csv.DictReader(f))
    windows = {}
    with gzip.open(out/'windows.csv.gz','rt') as f:
        reader = csv.reader(f)
        assert next(reader)[3:]==[f'start_{i}' for i in range(211)]
        for m,c,seed,*values in reader:
            assert len(values)==211 and all(len(v)==1 and v.isdecimal() for v in values)
            group = windows.setdefault(m+'_'+c,[])
            assert int(seed)==181001+len(group)
            group.append(''.join(values))
    for r in rows:
        if r['case']=='pooled':
            continue
        a = windows[r['method']+'_'+r['case']]
        assert len(a)==180 and sum(v>'1' for s in a for v in s)==int(r['failed'])
    with (out/'sensitivity.csv').open() as f:
        cuts = list(csv.DictReader(f))
    with (out/'paired.csv').open() as f:
        paired = [r for r in csv.DictReader(f) if r['reference']=='MSE']
    data = json.dumps(dict(rows=rows,windows=windows,cuts=cuts,paired=paired),separators=(',',':'))
    html = Path(__file__).with_name('dashboard.html').read_text()
    (out/'comparison.html').write_text(html.replace('__DATA__',data))


if __name__=='__main__':
    build(Path(sys.argv[1]))
