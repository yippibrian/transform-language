#!/bin/sh
# Run from any working directory. PYTHON must be absolute or on PATH.
set -eu
root=$(cd "$(dirname "$0")" && pwd)
P=${PYTHON:-python3}
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
for folder in partitions observations symmetry collections moments weaving exceptions motion; do
    cp -R "$root/$folder" "$out/"
done
cd "$out"
export PYTHONDONTWRITEBYTECODE=1
echo 'PARTITIONS · reconstruct certificates before checking recorded hashes'
(cd partitions; "$P" -O discover.py; "$P" -O geometry.py)
shasum -a 256 -c "$root/ORIGINAL.sha256"
(cd partitions; "$P" check.py; "$P" structure.py; "$P" repair.py; clang++ -std=c++17 -O3 native.cpp -o spin; ./spin)
echo OBSERVATIONS
(cd observations; "$P" verify.py > v; diff verified.txt v; "$P" -O middle.py > m; diff middle.txt m; clang++ -std=c++17 -O3 bench.cpp -o wheel; ./wheel)
echo SYMMETRY
(cd symmetry; PYTHON="$P" sh replay.sh)
echo COLLECTIONS
(cd collections; sh build.sh; "$P" test.py; "$P" -O test.py; "$P" discover.py; "$P" recovery.py; "$P" replay.py)
echo MOMENTS
(cd moments; clang++ -O3 -ffp-contract=fast -shared -fPIC direct.cpp -o direct.so; clang++ -std=c++17 -O3 tables.cpp -o tables; "$P" moments.py; "$P" modular.py; ./tables; "$P" paths.py; "$P" regions.py)
echo WEAVING
(cd weaving; clang++ -std=c++17 -O3 loom.cpp -o loom; ./loom; "$P" weave.py)
echo EXCEPTIONS
(cd exceptions; for i in space exceptions; do clang++ -std=c++17 -O3 "$i.cpp" -o "$i"; "./$i"; done; "$P" discover.py > d; diff discovery.txt d)
echo MOTION
(cd motion; for i in words context boundary audit repair selective certify adaptive contact hinge; do "$P" "$i.py"; done; clang++ -std=c++17 -O3 rolling.cpp -o rolling; ./rolling)
