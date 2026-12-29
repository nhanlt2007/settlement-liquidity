"""Retired V23 cohorts for design, disjoint V24 holdout."""
FIT = range(231001,231401)
TUNE = range(232001,232201)
DEV = [*FIT,*TUNE]
TEST = range(241001,241401)
assert len(set(DEV))==600 and not set(TEST).intersection(DEV)
