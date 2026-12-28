"""Create a standalone comparison from audited tables only."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys



def build(out):
    def read(name):
        with (out/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))
    dates,grid = {},defaultdict(list)
    for r in read('windows'):
        grid[r['method']+'/'+r['seed']].append(int(r['misses']))
        dates[r['start']] = r['end']
    template = Path(__file__).with_name('template.html').read_text()
    payload = dict(summary=read('summary'),windows=grid,dates=list(dates.items()),
                   bounds=[dict(method=r['method'],floor_only=r['hindsight_floor']) for r in read('summary')],states=read('states'))
    (out/'comparison.html').write_text(template.replace('__DATA__',json.dumps(payload,separators=(',',':'))))


if __name__=='__main__':
    build(Path(sys.argv[1]))
