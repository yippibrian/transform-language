#!/bin/sh
set -eu
cd "$(dirname "$0")"
P=${PYTHON:-python3}
C=${CXX:-c++}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1
for item in solids:solid synth:synth search:search rotation_bound:rotation; do
  for flag in normal optimized; do
    if [ "$flag" = normal ]; then "$P" "${item%:*}.py" >"$tmp/out"; else "$P" -O "${item%:*}.py" >"$tmp/out"; fi
    diff -u "${item#*:}-results.txt" "$tmp/out"
  done
done
for name in cube wheel; do
  "$C" -O3 -std=c++17 -Wall -Wextra -Werror "$name.cpp" -o "$tmp/$name"
  "$tmp/$name" >"$tmp/$name.txt"
  cat "$tmp/$name.txt"
done
"$P" - "$tmp" <<'PY'
from pathlib import Path
import sys
d=Path(sys.argv[1])
def checks(f,first,n,cols):
    rows=[s.split() for s in (d/f).read_text().splitlines()][first:first+n]
    if len(rows)!=n or any(len({r[i] for r in rows})!=1 for i in cols):
        raise RuntimeError((f,rows))
checks('cube.txt',1,5,[4])
checks('wheel.txt',2,5,[4,6,8])
checks('wheel.txt',7,2,[2])
print('PASS: exact outputs in both modes, native controls and matched checksums')
PY
