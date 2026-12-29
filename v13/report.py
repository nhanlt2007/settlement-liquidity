"""One offline view, isolated benchmark and date map per scenario."""
from collections import defaultdict
import csv
import gzip
import json
from pathlib import Path
import sys


def load(out):
    def read(name):
        with (out/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))
    dates,grid = {},defaultdict(list)
    for row in read('windows'):
        grid[row['method']+'/'+row['seed']].append(int(row['misses']))
        dates[row['start']] = row['end']
    return dict(summary=read('summary'),windows=grid,dates=list(dates.items()),states=read('states'))


def build(out,version='V13',methods=None,extend=None):
    template = Path(__file__).with_name('template.html').read_text()
    data = {scenario:load(out/scenario) for scenario in ('clean','mild','standard','severe','shift','merchant','outage','joint')}
    with (out/'information.csv').open() as f:
        for row in csv.DictReader(f):
            data[row['case']]['info'] = row
    with (out/'overview.csv').open() as f:
        for row in csv.DictReader(f):
            data[row['case']]['overview'] = row
    closed = defaultdict(list)
    with gzip.open(out/'messages.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            closed[row['case'],row['seed']].append((int(row['offline']),int(row['bookings'])))
    for (case,seed),values in closed.items():
        data[case].setdefault('availability',{})[seed] = values
    config = dict(primary=version,seeds=list(data['standard']['availability']),
                  methods=(['MSE','V11','V12_K12','V13','LEAN','SAFE','ECON','MSE_INFO']
                           if version=='V13' else ['MSE','MSE_INFO','ECON','V13','V14','SAFE','LEAN']))
    if methods is not None:
        config['methods'] = methods
    if extend is not None:
        template = extend(template,data)
    days = int(data['standard']['summary'][0]['days'])
    goals = 'regret thấp hơn MSE' if version=='V13' else 'regret và chi phí thấp hơn MSE'
    template = (template.replace('__PRIMARY__',version)
                .replace('__N__',str(len(config['seeds'])))
                .replace('__DAYS__',format(days,',').replace(',','.'))
                .replace('__GOALS__',goals))
    template = template.replace('__CONFIG__',json.dumps(config))
    payload = json.dumps(data,separators=(',',':')).replace('<',r'\u003c')
    (out/'comparison.html').write_text(template.replace('__DATA__',payload))


if __name__=='__main__':
    build(Path(sys.argv[1]))
