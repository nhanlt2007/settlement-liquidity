"""Self-contained comparison. No external scripts or web services."""
import csv
import gzip
import json
from pathlib import Path
import sys
import statistics


def main(out):
    def read(name):
        with (out/name).open() as f:
            return list(csv.DictReader(f))
    summary=read("summary.csv")
    paired=read("paired.csv")
    detail=read("by_seed.csv")
    traces={}
    with gzip.open(out/"daily.csv.gz","rt") as f:
        for r in csv.DictReader(f):
            traces.setdefault(r['method'],{}).setdefault(r['seed'],[]).append(r)
    impact=[]
    def by_day(m):
        return [r for path in traces[m].values() for r in path]
    for m in ('MSE','V2','ROLL','MATCHED'):
        pairs=list(zip(by_day('BLEND'),by_day(m),strict=True))
        for guarded in [False,True]:
            selected=[(x,y) for x,y in pairs if (int(x['prior'])>0)==guarded]
            def diff(col):
                return statistics.mean(float(x[col])-float(y[col]) for x,y in selected)
            impact.append(dict(reference=m,guarded=int(guarded),days=len(selected),
                         change_reserve=diff('reserve'),change_regret=diff('regret'),
                         contribution=diff('regret')*len(selected)/len(pairs)))
    with (out/"impact.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,list(impact[0].keys()),lineterminator="\n")
        writer.writeheader()
        writer.writerows(impact)
    series={m:{seed:[[r['day'],round(float(r['y']),6),int(float(r['reserve'])),
                       int(r['violated'])] for r in rows] for seed,rows in group.items()}
                       for m,group in traces.items()}
    blob=json.dumps([summary,paired,detail,series],separators=(',',':')).replace('<','\\u003c')
    template=Path(__file__).with_name("dashboard.html").read_text()
    (out/"comparison.html").write_text(template.replace("/*DATA*/",blob))


if __name__=="__main__":
    main(Path(sys.argv[1]))
