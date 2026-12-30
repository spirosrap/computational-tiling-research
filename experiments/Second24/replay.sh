#!/bin/sh
set -eu
cd "$(dirname "$0")"
py=${PYTHON:-python3}
cc=${CXX:-c++}
mode=${1:-cases}
case "$mode" in cases|independent|all) ;; *) echo "usage: sh replay.sh [cases|independent|all]" >&2; exit 2;; esac
run_py() { "$py" -B -u "$@"; }
compile_unit() { "$cc" -std=c++17 -O3 -UNDEBUG "checks/$1.cpp" -o "$work/$1"; }
run_py -c 'import sys; assert __debug__ and sys.version_info >= (3,10) and sys.byteorder=="little"'
run_py manifest.py
work=$(mktemp -d "$PWD/.verify.XXXXXXXX")
printf 'Work directory %s\n' "$work"
orders=$(run_py -c 'import json; print(*json.load(open("results/config.json"))["orders"])')
idx() { run_py checks/indexed.py "$1" "$work" "${2:-}"; }
idx check
if [ "$orders" = 24 ]; then run_py checks/parts.py; fi
for name in halves unpack grid2 fans explore; do compile_unit "$name"; done
run_py checks/controls.py "$work"
for n in $orders; do
 "$work/unpack" 1 <"results/$n.high" >"$work/$n.high.txt"
 cmp "$work/$n.high.txt" "results/$n.high.txt"
 "$work/halves" <"$work/$n.high.txt" >"$work/$n.k2"
 cmp "$work/$n.k2" "results/$n.k2"
 set -- "$work" "$work/halves" "$n"
 if [ "$mode" != cases ]; then set -- "$@" independent; fi
 run_py checks/extras.py "$@"
 cmp "results/$n.details.json" "$work/$n.details.json"
done
run_py checks/report.py "$work"
cmp results/table.tsv "$work/table.tsv"
cmp results/additional.tsv "$work/additional.tsv"
if [ "$mode" = all ]; then
 for name in direct base; do compile_unit "$name"; done
 for n in $orders; do
  echo "Regenerating simple boundaries and the population for $n"
  if [ "$n" = 20 ]; then
   idx periods
   "$work/direct" 20 1 >"$work/unsorted.bin"
   "$work/base" 20 results "$work" <"$work/unsorted.bin" >"$work/d20.bin"
   input=results/20.base
   k=0
  else
   "$work/direct" "$n" "$n" >"$work/d$n.bin"
   "$work/base" "$n" results "$work" <"$work/d$n.bin" >"$work/$n.base"
   input="$work/$n.base"
   k="$n"
  fi
  idx basis "$n"
  "$work/fans" 2 540 0 <"$input" >"$work/$n.a"
  "$work/fans" 2 15000 1 <"$work/$n.a" >"$work/$n.b"
  "$work/explore" 2 100000 1 <"$work/$n.b" >"$work/$n.high"
  idx early "$n"
  if [ "$n" = 24 ]; then run_py checks/parts.py "$work"; fi
  "$work/grid2" sample "$k" "results/$n.high" <"$input" >"$work/$n.secondary" 2>"$work/$n.grid"
  test ! -s "$work/$n.secondary"
  tail -5 "results/$n.grid" >"$work/end"
  tail -5 "$work/$n.grid" | cmp "$work/end" -
  cat "$work/end"
 done
fi
if [ "${KEEP:-0}" = 1 ]; then
 printf 'Retained work directory %s\n' "$work"
else
 case "$work" in "$PWD"/.verify.????????) rm -rf "$work";; *) exit 2;; esac
fi
echo "PASS second-corona checks for groups $orders mode $mode"
