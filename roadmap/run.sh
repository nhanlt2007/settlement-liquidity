#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
export PYTHONDONTWRITEBYTECODE=1
if [ "$(uname -s)" = Darwin ]; then
  lib="$("$PYTHON" -c 'import importlib.util,pathlib; print(pathlib.Path(importlib.util.find_spec("torch").origin).parent/"lib")')"
  export DYLD_LIBRARY_PATH="$lib${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
fi
"$PYTHON" -m roadmap.locks
"$PYTHON" -m unittest -v
"$PYTHON" -m roadmap.year3_release.publication --recompute --check
"$PYTHON" -m roadmap.year3_release.demo --mode mock
"$PYTHON" -m roadmap.locks
