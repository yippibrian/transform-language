#!/bin/sh
# Run from any working directory. PYTHON must be absolute or on PATH.
set -eu
root=$(cd "$(dirname "$0")" && pwd)
P=${PYTHON:-python3}
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cp -R "$root"/mv0* "$out"/
cd "$out"
export PYTHONDONTWRITEBYTECODE=1
echo 'MV003 · reconstruct certificates before checking recorded hashes'
(cd mv003; "$P" -O discover.py; "$P" -O geometry.py)
shasum -a 256 -c "$root/ORIGINAL.sha256"
(cd mv003; "$P" check.py; "$P" structure.py; "$P" repair.py; clang++ -std=c++17 -O3 native.cpp -o spin; ./spin)
echo MV004
(cd mv004; "$P" verify.py > v; diff verified.txt v; "$P" -O middle.py > m; diff middle.txt m; clang++ -std=c++17 -O3 bench.cpp -o wheel; ./wheel)
echo MV005
(cd mv005; PYTHON="$P" sh replay.sh)
echo MV006
(cd mv006; sh build.sh; "$P" test.py; "$P" -O test.py; "$P" discover.py; "$P" recovery.py; "$P" replay.py)
echo MV007
(cd mv007; clang++ -O3 -ffp-contract=fast -shared -fPIC direct.cpp -o direct.so; clang++ -std=c++17 -O3 tables.cpp -o tables; "$P" moments.py; "$P" modular.py; ./tables; "$P" paths.py; "$P" regions.py)
echo MV008
(cd mv008; clang++ -std=c++17 -O3 loom.cpp -o loom; ./loom; "$P" weave.py)
echo MV009
(cd mv009; for i in space exceptions; do clang++ -std=c++17 -O3 "$i.cpp" -o "$i"; "./$i"; done; "$P" discover.py > d; diff discovery.txt d)
echo MV010
(cd mv010; for i in words context boundary audit repair selective certify adaptive contact hinge; do "$P" "$i.py"; done; clang++ -std=c++17 -O3 rolling.cpp -o rolling; ./rolling)
