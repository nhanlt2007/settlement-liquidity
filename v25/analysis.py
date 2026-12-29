"""Compute the acceptance gates, paired ablations and empirical 3D Pareto set."""
import csv
import json
from pathlib import Path
import sys
from v5.audit import write
from v25.audit import CASES,METHODS
from v25.model import ABLATIONS

HEADLINE = ('MSE','V23','V24_LEAN','V25')


def records(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def dominates(a,b):
    pairs = [(float(a[k]),float(b[k])) for k in ('regret','cost','window_violation')]
    return all(x<=y for x,y in pairs) and any(x<y for x,y in pairs)


def main(out):
    data = {(r['method'],r['case']):r for r in records(out/'summary.csv')}
    ci = {(r['reference'],r['case'],r['metric']):r for r in records(out/'paired.csv')}
    passed = {}
    for m in METHODS:
        count = 0
        for c in CASES:
            row,b = data[m,c],data['MSE',c]
            yes = (float(row['cost'])<float(b['cost']) and float(row['regret'])<float(b['regret'])
                   and int(row['failed'])==0 and float(row['worst_rate'])<.05)
            assert int(row['pass_all'])==int(yes)
            count += int(yes)
        passed[m] = count
    for s in records(out/'signals.csv'):
        row = data['V25',s['case']]
        assert int(s['misses'])==int(row['misses'])
        assert abs(int(s['reserve_sum'])/int(s['days'])+float(row['penalty'])-float(row['cost']))<1e-10
    comparison,pareto,ablation = [],[],[]
    for c in (*CASES,'pooled'):
        for m in METHODS:
            r = data[m,c]
            others = [j for j in METHODS if dominates(data[j,c],r)]
            pareto.append(dict(case=c,method=m,regret=r['regret'],cost=r['cost'],
                               tail_violation=r['window_violation'],failed=r['failed'],windows=r['windows'],
                               worst_rate=r['worst_rate'],frontier=int(not others),dominated_by='|'.join(others)))
            if c=='pooled':
                fields = 'method mae regret regret_change cost_change cost failed windows window_violation worst_rate'
                comparison.append(dict(**{k:r[k] for k in fields.split()},passed=passed[m],scenarios=len(CASES)))
            if m in ABLATIONS:
                cost = ci[m,c,'cost']
                ablation.append(dict(case=c,disabled=ABLATIONS[m],method=m,
                    cost_off=r['cost'],cost_on=data['V25',c]['cost'],
                    on_minus_off=cost['difference'],low=cost['low'],high=cost['high'],
                    regret_on_minus_off=ci[m,c,'regret']['difference'],failed_off=r['failed'],
                    failed_on=data['V25',c]['failed'],windows=r['windows']))
    write(out,'comparison',[r for r in comparison if r['method'] in HEADLINE])
    write(out,'all_methods',comparison)
    write(out,'pareto',pareto)
    write(out,'ablation',ablation)
    severe = float(data['V25','severe']['cost_change'])
    stop = dict(project_end='V25',passed=passed['V25'],scenarios=len(CASES),severe_cost_change=severe,
                trigger_low_pass=passed['V25']<=3,trigger_severe=severe>=.01,
                kill_switch=passed['V25']<=3 or severe>=.01,accepted=passed['V25']==8,
                safety_passed=sum(int(data['V25',c]['failed'])==0 for c in CASES))
    (out/'gates.json').write_text(json.dumps(stop,indent=2)+'\n')
    print(stop)


if __name__=='__main__':
    main(Path(sys.argv[1]))
