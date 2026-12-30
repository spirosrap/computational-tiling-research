#!/bin/sh
set -eu
cd "$(dirname "$0")"
mode=${1:-all}
case "$mode" in all|first|audit|examples) ;; *) echo 'modes are all, first, audit and examples' >&2; exit 2;; esac
py=${PYTHON:-python3}
cc=${CXX:-c++}
run_py() { "$py" -B -u "$@"; }
run_py -c 'import sys; assert __debug__ and sys.version_info>=(3,10); print(sys.version)'
run_py manifest.py
run_py checks/algebra.py
run_py checks/controls.py
(cd RealLengths && run_py check_manifest.py && run_py checks/line.py seed)
if [ "$mode" = examples ]; then echo 'PASS Collars13 examples and seed only'; exit 0; fi
scratch=$(mktemp -d "$PWD/.scratch.XXXXXXXX")
cleanup() {
 case "$scratch" in "$PWD"/.scratch.????????) rm -rf "$scratch";; esac
}
trap cleanup EXIT
trap 'exit 2' INT HUP TERM
build() { "$cc" -std=c++17 -UNDEBUG -ftrapv -O3 "checks/$1.cpp" -o "$scratch/$1"; }
run_py checks/reduction.py
run_py checks/reverse.py
run_py checks/lines.py "$scratch" request
build geometric
"$scratch/geometric" <"$scratch/input" >"$scratch/output"
run_py checks/lines.py "$scratch" report
if [ "$mode" = audit ]; then echo 'PASS Collars13 certificates without exhaustive partitioning'; exit 0; fi
run_py checks/ports.py "$scratch"
build sweep
"$scratch/sweep" "$scratch" >"$scratch/stats"
cmp "$scratch/stats" results/partitions.tsv
LC_ALL=C sort "$scratch/open" >"$scratch/solutions"
cmp "$scratch/solutions" results/residual.txt
echo 'PASS first enumeration and all 1069 residual cases'
if [ "$mode" = all ]; then
 run_py checks/circles.py "$scratch"
 build blocks
 "$scratch/blocks" "$scratch/words" results/table.tsv results/partitions.tsv results/residual.txt
fi
echo "PASS Collars13 $mode"
