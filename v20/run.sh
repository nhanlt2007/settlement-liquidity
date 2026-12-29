#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
if [ "$(uname -s)" = Darwin ]; then
  lib="$("$PYTHON" -c 'import importlib.util,pathlib; print(pathlib.Path(importlib.util.find_spec("torch").origin).parent/"lib")')"
  export DYLD_LIBRARY_PATH="$lib${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
fi
out="${1:-reruns/v20}"
mkdir -p "$out"
"$PYTHON" -B -m unittest -v
"$PYTHON" -B -m v20.cache "$out/train"
"$PYTHON" -B -m v20.search "$out/train" "$out"
"$PYTHON" -B -m v20.select "$out"
"$PYTHON" -B -m v20.verify_search "$out/train" "$out"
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
    check(json.loads((Path("v20/results")/name).read_text()),json.loads((Path(sys.argv[1])/name).read_text()))
PY
"$PYTHON" -B -m v20.prepare "$out/inputs"
"$PYTHON" -B -m v20.validate "$out/inputs" "$out/test"
"$PYTHON" -B -m v20.audit "$out/test"
"$PYTHON" -B -m v20.recheck "$out/test"
"$PYTHON" -B -m v20.confirm "$out/confirm_inputs"
"$PYTHON" -B -m v20.confirm_eval "$out/confirm_inputs" "$out/confirm"
"$PYTHON" -B -m v20.audit "$out/confirm"
"$PYTHON" -B -m v20.recheck "$out/confirm"
"$PYTHON" -B -m v20.report "$out/test"
"$PYTHON" -B -m v20.report "$out/confirm"
"$PYTHON" -B -m v20.bound "$out/test"
"$PYTHON" -B -m v20.bound "$out/confirm"
