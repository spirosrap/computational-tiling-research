#!/bin/sh
# Offline, local only. The temporary tree is created below this extraction.
set -eu
cd "$(dirname "$0")"
mode=${1:-all}
case "$mode" in
  cases|core|all) ;;
  *) echo "usage: sh replay.sh [cases|core|all]" >&2; exit 2 ;;
esac
py=${PYTHON:-python3}
cc=${CXX:-c++}
run_py() { "$py" -B -u "$@"; }
run_py -c 'import sys; assert sys.version_info>=(3,10) and __debug__ and sys.byteorder=="little"; print(sys.version)'
run_py manifest.py SHA256SUMS .
work=$(mktemp -d "$PWD/.verify.XXXXXXXX")
clear_build() {
 case "$work" in "$PWD"/.verify.????????) rm -rf "$work";; esac
}
trap clear_build EXIT
trap 'exit 2' INT HUP TERM
compile_unit() { "$cc" -O3 -std=c++17 -UNDEBUG "checks/$1.cpp" -o "$work/$1"; }
for name in grid audit halves; do compile_unit "$name"; done
echo 'Checking corruptions, revised periods, witnesses and all exceptional shapes'
run_py checks/controls.py "$work"
run_py checks/witness.py all >"$work/public-witnesses.jsonl"
cmp results/public-witnesses.jsonl "$work/public-witnesses.jsonl"
run_py checks/special.py "$work/halves" "$work/special.json"
cmp results/special.json "$work/special.json"
if [ "$mode" = cases ]; then echo 'PASS cases'; exit 0; fi
for name in all direct cross balls; do compile_unit "$name"; done
echo 'Enumerating connected shapes and computing mandatory inward sectors'
"$work/all" 20 "$work/20-r.txt" >"$work/20-s.txt" 2>"$work/20.log"
cmp results/20.log "$work/20.log"
echo 'Independently enumerating boundary words and retesting the inward cells'
"$work/direct" 20 >"$work/direct20.bin" 2>"$work/direct20.log"
cmp results/direct20.log "$work/direct20.log"
run_py manifest.py results/enumeration.sha256 "$work"
"$work/cross" "$work/20-r.txt" "$work/20-s.txt" "$work/direct20.bin" >"$work/cross.log"
cmp results/cross.log "$work/cross.log"
cat "$work/cross.log"
echo 'Testing distance three. The second search on every referral is uncapped'
run_py checks/periods.py labels "$work/labels"
"$work/audit" "$work/labels" "$work/20-s.txt" "$work/positive.txt" "$work/negative.txt" >"$work/angular.log"
cmp results/angular.log "$work/angular.log"
run_py manifest.py results/angular.sha256 "$work"
tail -1 "$work/angular.log"
echo 'Checking every HNF quotient and every six-corona ball'
run_py checks/periods.py confirm "$work/positive.txt" "$work/six.tiles" >"$work/periods.log"
cmp results/periods.log "$work/periods.log"
cat "$work/periods.log"
"$work/balls" <"$work/six.tiles" >"$work/six.balls" 2>"$work/balls.log"
cmp results/balls.log "$work/balls.log"
run_py manifest.py results/balls.sha256 "$work"
cat "$work/balls.log"
run_py checks/tables.py --table "$work" >"$work/table.tsv"
cmp results/table.tsv "$work/table.tsv"
tail -1 "$work/table.tsv"
if [ "$mode" = all ]; then
 echo 'Independent whole-copy geometry for all 8,516,223 angular negatives'
 "$work/grid" "$work/labels" <"$work/20-s.txt" >"$work/grid-all.txt" 2>"$work/grid.log"
 cmp results/grid.log "$work/grid.log"
 run_py manifest.py results/grid.sha256 "$work"
 run_py checks/tables.py --grid "$work"
 tail -1 "$work/grid.log"
fi
echo "PASS $mode"
