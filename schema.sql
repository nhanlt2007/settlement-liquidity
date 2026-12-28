PRAGMA foreign_keys=ON;
CREATE TABLE contracts(
 ref TEXT PRIMARY KEY, merchant TEXT NOT NULL, valid_from TEXT NOT NULL, valid_to TEXT NOT NULL,
 available TEXT NOT NULL, unit TEXT NOT NULL, CHECK(valid_from<=valid_to)
) STRICT;
CREATE TABLE ledger(
 id INTEGER PRIMARY KEY, day TEXT NOT NULL, merchant TEXT NOT NULL,
 gross INTEGER NOT NULL CHECK(gross>0), paid INTEGER NOT NULL CHECK(paid>=0),
 ref TEXT, quote TEXT, bps INTEGER CHECK(bps BETWEEN 0 AND 10000),
 confidence REAL NOT NULL CHECK(confidence BETWEEN 0 AND 1)
) STRICT;
CREATE INDEX by_day ON ledger(day,id);
CREATE TABLE truth(
 id INTEGER PRIMARY KEY REFERENCES ledger(id), mismatch INTEGER NOT NULL CHECK(mismatch IN (0,1)),
 invalid INTEGER NOT NULL CHECK(invalid IN (0,1)), cause TEXT NOT NULL
) STRICT;
CREATE TABLE cash(
 day TEXT PRIMARY KEY, outflow INTEGER NOT NULL CHECK(outflow>=0),
 inflow INTEGER NOT NULL CHECK(inflow>=0)
) STRICT;
