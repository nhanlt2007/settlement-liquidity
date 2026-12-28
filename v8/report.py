"""Standalone comparison, with no external assets or network callbacks."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys


def build(out):
    payload = {}
    for stage in ('test','second'):
        def read(name):
            with (out/stage/(name+'.csv')).open() as f:
                return list(csv.DictReader(f))
        dates,grid = {},defaultdict(list)
        for r in read('windows'):
            grid[r['method']+'/'+r['seed']].append(int(r['misses']))
            dates[r['start']] = r['end']
        payload[stage] = dict(summary=read('summary'),windows=grid,dates=list(dates.items()),
            bounds=read('hindsight'),states=read('states'),quantiles=read('quantiles'),changes=read('adjustments'))
    template = Path(__file__).with_name('template.html').read_text()
    (out/'comparison.html').write_text(template.replace('__DATA__',json.dumps(payload,separators=(',',':'))))


if __name__=='__main__':
    build(Path(sys.argv[1]))
