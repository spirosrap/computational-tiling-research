#!/bin/sh
set -eu
cd "$(dirname "$0")"
py=${PYTHON:-python3}
cc=${CXX:-c++}
run_py() { "$py" -B -u "$@"; }
run_py -c 'import sys; assert __debug__ and sys.version_info >= (3,10)'
run_py manifest.py
work=$(mktemp -d "$PWD/.verify.XXXXXXXX")
clear_build() {
 case "$work" in "$PWD"/.verify.????????) rm -rf "$work";; esac
}
trap clear_build EXIT
trap 'exit 2' INT HUP TERM
compile_unit() { "$cc" -O3 -std=c++17 -ftrapv -UNDEBUG "$1.cpp" -o "$work/${1##*/}"; }
for unit in checks/sweep checks/geometric seed/halves; do compile_unit "$unit"; done
run_py checks/start.py "$work"
"$work/sweep" "$work" >"$work/table"
cmp "$work/table" results/partitions.tsv
run_py checks/models.py >"$work/tilings"
cmp "$work/tilings" results/tilings.tsv
run_py checks/resolve.py "$work"
run_py checks/endings.py "$work/geometric"
run_py seed/verify4.py "$work/halves"
sh Pockets11/replay.sh
echo 'PASS Collars11'
