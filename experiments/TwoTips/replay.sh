#!/bin/sh
# Exact offline verification of the two-acute-corner supplement.
set -eu
cd "$(dirname "$0")"
mode=${1:-all}
case "$mode" in seed|high|all|both) ;; *) echo 'usage: sh replay.sh [seed|high|all|both]' >&2; exit 2;; esac
py=${PYTHON:-python3}
run_py() { "$py" -B -u "$@"; }
run_py -c 'import sys; assert sys.version_info >= (3,10); print(sys.version)'
run_py check_manifest.py
run_py checks/snap.py
if [ "$mode" = seed ]; then echo 'PASS seed'; exit 0; fi
cxx=${CXX:-c++}
build=$(mktemp -d "$PWD/.verify.XXXXXXXX")
clear_build() {
 case "$build" in "$PWD"/.verify.????????) rm -rf "$build";; esac
}
trap clear_build EXIT
trap 'exit 2' INT HUP TERM
compile_test() { "$cxx" -std=c++17 -O3 -UNDEBUG "checks/$1.cpp" -o "$build/$1"; }
for unit in support quickangles halves; do compile_test "$unit"; done
run_py checks/controls.py "$build"
run_py checks/complete.py "$build/halves"
if [ "$mode" = high ]; then echo 'PASS high'; exit 0; fi
compile_test duo
echo 'Enumerating the two-tip class and testing forced contacts'
"$build/duo" "$build/rejected.txt" >"$build/survived.txt" 2>"$build/first.log"
cmp results/first.log "$build/first.log"
run_py checks/ledger.py partition "$build"
echo 'Rechecking all implicit support exclusions without any search limit'
"$build/support" <"$build/support.in" >"$build/support.out"
"$build/quickangles" <"$build/angular.in" >"$build/angular.out"
run_py checks/ledger.py decisions "$build"
if [ "$mode" = both ]; then
 compile_test second
 echo 'Independent traversal, filled strips and local angle demands'
 "$build/second" "$build/other-rejected.txt" >"$build/other-survived.txt" 2>"$build/second.log"
 cmp results/second.log "$build/second.log"
 cmp "$build/other-rejected.txt" "$build/rejected.txt"
 cmp "$build/other-survived.txt" "$build/survived.txt"
 echo 'PASS both generators and both groups agree byte for byte'
fi
echo "PASS $mode"
