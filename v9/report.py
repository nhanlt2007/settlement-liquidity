"""Self-contained local explorer for the fitted bounds and the separate replay."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys


def build(out):
    def read(name,folder=out):
        with (folder/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))
    dates,grid = {},defaultdict(list)
    for r in read('windows'):
        grid[r['method']+'/'+r['seed']].append(int(r['misses']))
        dates[r['start']] = r['end']
    payload = dict(summary=read('summary'),windows=grid,dates=list(dates.items()),
                   states=read('states'),repeat=read('repeat_risk'),
                   limits=read('bounds',out.parent),spread=read('spread',out.parent))
    template = Path(__file__).with_name('template.html').read_text()
    (out/'comparison.html').write_text(template.replace('__DATA__',json.dumps(payload,separators=(',',':'))))


if __name__=='__main__':
    build(Path(sys.argv[1]))
