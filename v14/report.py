"""Render the audited V14 experiment with the shared V13 offline dashboard."""
from pathlib import Path
import sys
from v13.report import build


if __name__=='__main__':
    build(Path(sys.argv[1]), version='V14')
