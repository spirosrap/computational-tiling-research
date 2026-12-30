#!/bin/sh
# Offline. No persistent settings, services or site access.
set -eu
cd "$(dirname "$0")"
py=${PYTHON:-python3}
cc=${CXX:-c++}
mode=${1:-cases}
case "$mode" in cases|positive|all) ;; *) echo "usage: sh replay.sh [cases|positive|all]" >&2; exit 2;; esac
run_py() { "$py" -B -u "$@"; }
compile_unit() { "$cc" -std=c++17 -O3 -UNDEBUG "checks/$1.cpp" -o "$work/$1"; }
stream() { run_py checks/streams.py "$1" "$work" "${2:-}"; }
run_py -c 'import sys; assert __debug__ and sys.version_info >= (3,10) and sys.byteorder=="little"'
run_py manifest.py
work=$(mktemp -d "$PWD/.verify.XXXXXXXX")
printf 'Work directory %s\n' "$work"
orders=$(cat results/orders)
for name in halves unpack grid sanity; do compile_unit "$name"; done
stream prepare
if [ "$orders" = 24 ]; then run_py checks/parts.py; fi
cmp results/table.tsv "$work/table.tsv"
cat "$work/table.tsv"
run_py checks/sanity.py "$work"
run_py checks/cases.py "$work/halves" "$work"
for n in $orders; do cmp "results/$n.ledger.json" "$work/$n.ledger.json"; done
if [ "$orders" = 24 ]; then
 run_py checks/directory.py "$work"
 cmp results/cases.tsv "$work/cases.tsv"
fi
if [ "$mode" != cases ]; then compile_unit confirm; fi
if [ "$mode" = positive ]; then
 for n in $orders; do
  "$work/confirm" "$n" "results/$n" positive <"$work/$n.positive" >"$work/$n.checked" 2>"$work/$n.result"
  stream positive "$n"
 done
fi
if [ "$mode" = all ]; then
 for name in direct grow match; do compile_unit "$name"; done
 for n in $orders; do
  echo "Boundary walk at $n"
  "$work/direct" "$n" "$n" >"$work/d$n.bin" 2>"$work/d$n.log"
  cmp "results/d$n.log" "$work/d$n.log"
 done
 if [ "$orders" = "24" ]; then pairs="24"; else pairs="2122 23"; fi
 for j in $pairs; do
  case "$j" in
   2122) lo=21; hi=22; shards=6; set -- "$work/d21.bin" "$work/d22.bin" ;;
   23) lo=23; hi=23; shards=11; set -- "$work/d23.bin" ;;
   24) lo=24; hi=24; shards=31; set -- "$work/d24.bin" ;;
  esac
  echo "Area growth, orders $lo through $hi"
  "$work/grow" "$hi" "$lo" >"$work/g$j.bin" 2>"$work/g$j.log"
  cmp "results/g$j.log" "$work/g$j.log"
  stream hash "streams$j.sha"
  "$work/match" "$shards" "$work/g$j.bin" "$@" >"$work/equal$j" 2>"$work/cmp$j.log"
  cmp "results/equal$j" "$work/equal$j"
  cmp "results/cmp$j.log" "$work/cmp$j.log"
  cat "$work/equal$j"
 done
 for n in $orders; do
  echo "Every period, six disks, early angular proof and referral at $n"
  "$work/confirm" "$n" "results/$n" all "$work/$n.negative" <"$work/d$n.bin" >"$work/$n.checked" 2>"$work/$n.all"
  cmp "results/$n.checked" "$work/$n.checked"
  stream hash "$n.sha"
  if [ "$n" = 24 ]; then run_py checks/parts.py "$work"; fi
  head -c 256 "$work/$n.negative" | cmp "results/$n.sample" -
  tail -7 "results/$n.all" >"$work/end"
  tail -7 "$work/$n.all" | cmp "$work/end" -
  cat "$work/end"
  echo "Independent gap and whole-body verification at $n"
  "$work/grid" all "$n" <"$work/$n.negative" >"$work/$n.unresolved" 2>"$work/$n.grid"
  test ! -s "$work/$n.unresolved"
  tail -4 "results/$n.grid" >"$work/end"
  tail -4 "$work/$n.grid" | cmp "$work/end" -
  cat "$work/end"
 done
fi
if [ "${KEEP:-0}" = 1 ]; then
 printf 'Retained work directory %s\n' "$work"
else
 case "$work" in "$PWD"/.verify.????????) rm -rf "$work";; *) exit 2;; esac
fi
echo "PASS orders $orders mode $mode"
