"""Build an offline dashboard from the audited CSVs. No network dependencies."""
import csv
from collections import defaultdict
import json
from pathlib import Path
import sys


def main(folder):
    def read(name):
        with (folder/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))
    grid = defaultdict(list)
    dates = {}
    for row in read('windows'):
        key = '/'.join(row[k] for k in ('scenario','method','seed'))
        grid[key].append(int(row['misses']))
        dates[row['start']] = row['end']
    payload = dict(summary=read('summary'),windows=grid,dates=list(dates.items()))
    template = Path(__file__).with_name('template.html').read_text()
    (folder/'comparison.html').write_text(template.replace('__DATA__',json.dumps(payload,separators=(',',':'))))


if __name__=='__main__':
    main(Path(sys.argv[1]))
