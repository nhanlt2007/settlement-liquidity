#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
if [ "$(uname -s)" = Darwin ]; then
  lib="$("$PYTHON" -c 'import importlib.util,pathlib; print(pathlib.Path(importlib.util.find_spec("torch").origin).parent/"lib")')"
  export DYLD_LIBRARY_PATH="$lib${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
fi
out="${1:-reruns/v23}"
mkdir -p "$out"
"$PYTHON" -B -m unittest -v
"$PYTHON" -B -m v23.cache "$out/train"
"$PYTHON" -B -m v23.fit "$out/train"
"$PYTHON" -B -m v23.search "$out/train" "$out"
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
    check(json.loads((Path("v23/results")/name).read_text()),json.loads((Path(sys.argv[1])/name).read_text()))
PY
"$PYTHON" -B -m v23.prepare "$out/inputs"
"$PYTHON" -B -m v23.validate "$out/inputs" "$out/test"
"$PYTHON" -B -m v23.tail "$out/inputs" "$out/test"
"$PYTHON" -B -m v23.audit "$out/test"
"$PYTHON" -B -m v23.verify "$out/test"
"$PYTHON" -B -m v23.diagnostic "$out/inputs" "$out/test"
"$PYTHON" -B -m v23.recheck "$out/test"
"$PYTHON" -B -m v23.control "$out/test"
"$PYTHON" -B -m v23.evidence "$out"
"$PYTHON" -B -m v23.report "$out/test"
"$PYTHON" -B -m v23.chart "$out/test"
"$PYTHON" -B -m v23.tune_direct "$out/train" "$out"
cmp "$out/direct.json" v23/results/direct.json
"$PYTHON" -B -m v23.confirmation_inputs "$out/next_inputs"
"$PYTHON" -B -m v23.confirm "$out/next_inputs" "$out/confirm"
"$PYTHON" -B -m v23.audit "$out/confirm"
"$PYTHON" -B -m v23.verify "$out/confirm"
"$PYTHON" -B -m v23.recheck "$out/confirm"
"$PYTHON" -B -m v23.control "$out/confirm"
"$PYTHON" -B -m v23.chart "$out/confirm"
"$PYTHON" -B -m v23.report "$out/confirm"
