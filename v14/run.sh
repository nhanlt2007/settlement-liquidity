#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
if [ "$(uname -s)" = Darwin ]; then
  lib="$("$PYTHON" -c 'import importlib.util,pathlib; print(pathlib.Path(importlib.util.find_spec("torch").origin).parent/"lib")')"
  export DYLD_LIBRARY_PATH="$lib${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
fi
out="${1:-reruns/v14}"
mkdir -p "$out"
"$PYTHON" -B -m unittest -v
"$PYTHON" -B -m v13.data "$out/train"
"$PYTHON" -B -m v14.reference "$out"
"$PYTHON" -B -m v13.cache "$out/train"
"$PYTHON" -B -m v14.search "$out/train" "$out"
"$PYTHON" -B -m v14.tail "$out/train" "$out"
"$PYTHON" -B -m v14.select "$out"
"$PYTHON" -B - "$out" <<'PY'
from pathlib import Path
import json,sys,math
def check(a,b):
    if isinstance(a,dict):
        assert set(a)==set(b)
        for k in a: check(a[k],b[k])
    elif isinstance(a,list):
        for i,j in zip(a,b,strict=True):check(i,j)
    elif isinstance(a,float):
        assert math.isclose(a,b,rel_tol=1e-7,abs_tol=1e-9)
    else:
        assert a==b
for name in ("frozen.json",):
    check(json.loads((Path("v14/results")/name).read_text()),json.loads((Path(sys.argv[1])/name).read_text()))
PY
"$PYTHON" -B -m v14.prepare "$out/inputs"
"$PYTHON" -B -m v14.validate "$out/test" "$out/inputs"
"$PYTHON" -B -m v14.audit "$out/test"
"$PYTHON" -B -m v14.aggregate "$out/test"
"$PYTHON" -B -m v14.recheck "$out/test"
"$PYTHON" -B -m v14.report "$out/test"
