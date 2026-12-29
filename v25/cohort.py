"""Only retired V24 paths are available for fitting and policy selection."""
from v24.cohort import TEST as ARCHIVE,DEV as OLDER

FIT = ARCHIVE[:240]
TUNE = ARCHIVE[240:]
TEST = range(251001,251401)
assert not set(TEST).intersection([*ARCHIVE,*OLDER])
assert not set(FIT).intersection(TUNE)
