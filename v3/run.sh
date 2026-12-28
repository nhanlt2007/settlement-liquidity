#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
if [ "$(uname -s)" = Darwin ]; then
    lib="$("$PYTHON" -c 'import importlib.util,pathlib; print(pathlib.Path(importlib.util.find_spec("torch").origin).parent/"lib")')"
    export DYLD_LIBRARY_PATH="$lib${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
fi
out="${1:-reruns/roll-v3}"
mkdir -p "$out"
"$PYTHON" -B -m unittest -v
"$PYTHON" -B -m v3.paths "$out/train"
"$PYTHON" -B -m v3.select "$out/train" "$out/development"
cmp v3/results/frozen.json "$out/development/frozen.json"
"$PYTHON" -B -m v3.validate "$out/test"
"$PYTHON" -B -m v3.audit "$out/test"
"$PYTHON" -B -m v3.dashboard "$out/test"
