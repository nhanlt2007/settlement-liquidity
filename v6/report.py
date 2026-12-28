"""Offline exploration and a post-hoc diagnostic, never used for decisions."""
import csv
from collections import defaultdict
import gzip
import json
import math
from pathlib import Path
import sys


def read(folder,name):
    with (folder/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def perfect_guard(rows):
    """Hindsight lower bound for a fixed base and increases only on guard days."""
    last = -30
    regret = 0.
    for i,row in enumerate(rows):
        y = float(row['y'])
        assert y<=65
        q = int(row['q0'])
        if i-last<30:
            q = max(q,math.ceil(y))
        if y>q:
            last = i
        opt = float(row['oracle'])
        regret += (q+12*max(0,y-q)-opt)/max(1,opt)
    return regret/len(rows)


def build(out):
    summary,dates,grid,diagnostics = [],{},defaultdict(list),[]
    for stage in ('test','safety'):
        folder = out/stage
        total = {r['method']:float(r['regret']) for r in read(folder,'summary')}
        summary.extend(dict(scenario=stage,**r) for r in read(folder,'summary'))
        for r in read(folder,'windows'):
            grid[stage+'/'+r['method']+'/'+r['seed']].append(int(r['misses']))
            dates[r['start']] = r['end']
        paths = defaultdict(list)
        with gzip.open(folder/'daily.csv.gz','rt') as f:
            for r in csv.DictReader(f):
                if r['method']=='V6':
                    paths[r['seed']].append(r)
        assert len(paths)==20 and all(len(r)==240 for r in paths.values())
        lower = sum(perfect_guard(r) for r in paths.values())/len(paths)
        gap = total['V6']-total['MSE']
        diagnostics.append(dict(stage=stage,mse=total['MSE'],v6=total['V6'],perfect_guard=lower,
                                fraction_to_match=gap/(total['V6']-lower)))
    with (out/'hindsight.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,list(diagnostics[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(diagnostics)
    template = Path(__file__).with_name('template.html').read_text()
    payload = dict(summary=summary,windows=grid,dates=list(dates.items()))
    (out/'comparison.html').write_text(template.replace('__DATA__',json.dumps(payload,separators=(',',':'))))


if __name__=='__main__':
    build(Path(sys.argv[1]))
