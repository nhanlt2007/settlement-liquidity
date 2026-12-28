"""Offline views for all stages. Embed audited measurements only."""
import csv,gzip,json
from pathlib import Path
import sys


def main(root):
    study={}
    for stage in ('test','second','safety'):
        folder=root/stage
        def read(file):
            with (folder/file).open() as f:
                return list(csv.DictReader(f))
        data={'totals':{r['method']:r for r in read('summary.csv')},
              'paired':{r['method']+'-'+r['reference']:r for r in read('paired.csv')},
              'days':{}}
        with gzip.open(folder/'daily.csv.gz','rt') as f:
            for r in csv.DictReader(f):
                key=r['method']
                data['days'].setdefault(key,{}).setdefault(r['seed'],[]).append(
                    [int(r['reserve']),int(r['extra']),int(r['remaining']),int(r['violated'])])
                if key=='V4':
                    data.setdefault('y',{}).setdefault(r['seed'],[]).append(float(r['y']))
                    if 'dates' not in data:
                        data['dates']=[]
                    if len(data['dates'])<240:
                        data['dates'].append(r['day'])
        study[stage]=data
    template=Path(__file__).with_name("template.html").read_text()
    (root/"comparison.html").write_text(template.replace("/*STUDY*/",json.dumps(study,separators=(',',':')).replace('<','\\u003c')))


if __name__=="__main__":
    main(Path(sys.argv[1]))
