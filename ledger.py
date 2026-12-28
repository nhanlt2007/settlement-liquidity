"""Integer VND settlement, structured clause validation and paired stress replays."""
from datetime import date, timedelta
from functools import lru_cache
import math
import re
import sqlite3
from pathlib import Path
from time import perf_counter_ns

import numpy as np
from evidroute import Evidence, verify_quotes

ROOT = Path(__file__).resolve().parent
SCENARIOS = ["base", "ocr1", "ocr3", "ocr5", "number1", "number3", "number5", "delay", "joint", "outage"]


def fee(gross, bps):
    return (gross * bps + 5000) // 10000


def generate(path, cfg):
    if path.exists():
        raise FileExistsError(path)
    rng = np.random.default_rng(cfg["seed"])
    days = [(date(2024, 1, 1) + timedelta(i)).isoformat() for i in range(cfg["days"])]
    db = sqlite3.connect(path)
    db.executescript((ROOT / "schema.sql").read_text())
    clauses = {}
    for m in range(8):
        for version, start in enumerate(range(0, len(days), 180)):
            merchant = f"M{m:02}"
            ref = f"{merchant}-V{version}"
            b = 95 + m * 12 + version * 4
            unit = f"{merchant} fee {b} bps"
            db.execute("INSERT INTO contracts VALUES(?,?,?,?,?,?)",
                       (ref, merchant, days[start], days[min(start+179,len(days)-1)], days[start], unit))
            clauses[m, version] = merchant, ref, b, unit
    recs, truth, cash = [], [], []
    state = 0.
    for i, day in enumerate(days):
        state = .83 * state + rng.normal(0, .06)
        volume = np.exp(state + .12 * math.sin(i * 2 * math.pi / 7))
        total = 0
        for _ in range(cfg["transactions_per_day"]):
            m = int(rng.integers(8))
            merchant, ref, b, unit = clauses[m, i // 180]
            gross = int(rng.lognormal(13.2, .55) * volume)
            expected = gross - fee(gross, b)
            cause = rng.choice(["ok","round","fee","short"],p=[.951,.02,.018,.011])
            gap = {"ok":0, "round":1, "fee":fee(gross,30), "short":int(.08*gross)}[cause]
            paid = expected - gap
            total += paid
            confidence = float(rng.uniform(.93,1))
            error = rng.random()
            candidate = b
            if error < .01:
                ref = unit = None
            elif error < .02:
                unit = unit.replace(str(b)+" bps", str(b+25)+" bps")
                candidate += 25
            elif error < .026:
                candidate += 50
            elif error < .036:
                confidence = .75
            n = len(recs) + 1
            recs.append((n,day,merchant,gross,paid,ref,unit,candidate,confidence))
            truth.append((n,int(gap>1),int(error<.026),str(cause)))
        out = int((79 + 4 * math.sin(i*2*math.pi/7) + rng.normal(0,2.3))*1e6)
        cash.append((day,out,total))
    for table, rows in [("ledger",recs),("truth",truth),("cash",cash)]:
        db.executemany(f"INSERT INTO {table} VALUES("+",".join("?"*len(rows[0]))+")",rows)
    db.commit()
    db.close()


@lru_cache(maxsize=1024)
def space(bps):
    return Evidence([[1., bps/100.]])


def verify(merchant, source, quote, bps):
    if not source or not quote or bps is None:
        return "missing"
    match = re.fullmatch(re.escape(merchant)+r" fee ([0-9]{1,5}) bps", source)
    if not match or int(match[1]) > 10000:
        return "clause"
    if verify_quotes([source],[(0,quote)]) is None:
        return "quote"
    expected = int(match[1])
    # Native alignment is diagnostic. Exact integer equality is mandatory.
    a = space(expected).score([1.,bps/100.])
    if bps != expected or not a.accepts(max_residual=1e-8,min_cosine=.999999):
        return "number"
    return "valid"


def reconcile(row, cfg, gated):
    ident, day, merchant, gross, paid, ref, quote, bps, conf, source = row
    issue = verify(merchant,source,quote,bps) if gated else "unchecked"
    rate = bps if bps is not None else 0
    net = gross - fee(gross,rate)
    gap = paid - net
    flag = abs(gap) > cfg["tolerance_vnd"]
    bad = issue not in ("valid","unchecked")
    if bad or (gated and conf < cfg["min_conf"]):
        status = "ABSTAIN"
        if not bad:
            issue = "confidence"
    elif flag:
        status, issue = "REVIEW", "difference"
    else:
        status = "AUTO"
    score = (2 if bad else 0) + (1-conf if gated else 0) + min(abs(gap)/gross*20,1)
    return status,issue,gap,flag,score,net


def load(path):
    db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)
    db.execute("PRAGMA query_only=ON")
    cash = list(db.execute("SELECT day,outflow,inflow FROM cash ORDER BY day"))
    days = [r[0] for r in cash]
    if not days or any((date.fromisoformat(d)-date.fromisoformat(days[0])).days != i
                       for i,d in enumerate(days)):
        raise ValueError("Cash days must be consecutive ISO dates")
    batches = {day:[] for day in days}
    labels = {i:(m,b,c) for i,m,b,c in db.execute("SELECT * FROM truth")}
    for r in db.execute("""SELECT l.*, c.unit FROM ledger l LEFT JOIN contracts c
        ON c.ref=l.ref AND c.merchant=l.merchant AND c.available<=l.day
        AND l.day BETWEEN c.valid_from AND c.valid_to ORDER BY l.day,l.id"""):
        batches[r[1]].append(r)
    if any(not b for b in batches.values()) or set(labels)!={r[0] for b in batches.values() for r in b}:
        raise ValueError("Incomplete ledger or labels")
    db.close()
    return days, np.array([c[1:] for c in cash],dtype=np.int64),list(batches.values()),labels


def stress(row, u, case):
    kind = "ocr5" if case=="joint" else case
    if kind in ("base","delay","outage") or u>=int(kind[-1])/100 or row[7] is None:
        return row,False
    r = list(row)
    r[7] = (r[7]+300)%10001
    if kind.startswith("ocr"):
        r[6] = f"{r[2]} fee {r[7]} bps"
    return tuple(r),True


def cash_target(cash, start, case):
    incoming = cash[:,1].copy()
    if case in ("delay","joint","outage"):
        # Only shift within the held-out period. The final day is never delayed.
        for j in range(start,len(cash)-1,30):
            if case=="outage":
                incoming[j+1] += incoming[j]
                incoming[j] = 0
                continue
            for i in range(j,min(j+3,len(cash)-1)):
                transfer = int(cash[i,1])//3
                incoming[i] -= transfer
                incoming[i+1] += transfer
        assert incoming.sum()==cash[:,1].sum()
    return np.maximum(cash[:,0]-incoming,0)/1e6


def replay(batches, labels, start, case, cfg, writer):
    rng = np.random.default_rng(cfg["seed"]+1)
    features, diagnostics = {False:[],True:[]}, {False:[],True:[]}
    for i,batch in enumerate(batches):
        # Last batch has no next-day test target.
        test = start-1<=i<len(batches)-1
        disturbed = [stress(r,rng.random(),case if test else "base") for r in batch]
        for gate in [False,True]:
            sums = np.zeros(5)
            for row, injected in disturbed:
                begin = perf_counter_ns()
                status, reason, gap, flag, score, net = reconcile(row,cfg,gate)
                elapsed = (perf_counter_ns()-begin)/1e6
                auto = status=="AUTO"
                # Only cleared rows supply automatic net amounts. Aggregate gross
                # and exception counts remain observable for planning.
                sums += (row[3]/1e6, net/1e6 if auto else 0, auto,
                         status=="ABSTAIN",status=="REVIEW")
                if test:
                    actual, invalid, cause = labels[row[0]]
                    invalid = bool(invalid or injected)
                    diagnostics[gate].append((score,flag,actual,invalid,status=="ABSTAIN",
                                              auto,elapsed,injected,reason=="missing"))
                    if gate:
                        writer.writerow([case,row[0],row[1],row[5],row[7],status,reason,gap,
                                         int(injected),actual,int(invalid),cause])
            sums[2:] /= len(batch)
            features[gate].append(sums)
    return {k:np.array(v) for k,v in features.items()},diagnostics
