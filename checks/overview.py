"""Build a portable HTML comparison from verified synthetic summaries only."""
from pathlib import Path
import csv, json
root=Path(__file__).resolve().parents[1]

def main():
    data={k:json.loads((root/k/"rolling.json").read_text()) for k in ["confirmation","development"]}
    with (root/"holdout.csv").open() as f:
        for r in csv.DictReader(f):
            values={k:json.loads(v) for k,v in r.items() if k not in ("data_seed","method")}
            data.setdefault(r["data_seed"],{"base":{}})["base"][r["method"]]=values
    template=(root/"checks/overview.html").read_text()
    body=template.replace("/*DATA*/",json.dumps(data,separators=(",",":"),allow_nan=False).replace("<","\\u003c"))
    (root/"results.html").write_text(body)


if __name__=="__main__":
    main()
