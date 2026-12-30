#!/bin/sh
set -eu
cd "$(dirname "$0")"
py=${PYTHON:-python3}
cxx=${CXX:-c++}
run_py() { "$py" -B -u "$@"; }
run_py -c 'import sys; assert sys.version_info >= (3,10); print(sys.version)'
run_py check_manifest.py
run_py checks/line.py seed
run_py checks/controls.py
build=$(mktemp -d "$PWD/.check.XXXXXXXX")
clear_build() {
 case "$build" in "$PWD"/.check.????????) rm -rf "$build";; esac
}
trap clear_build EXIT
trap 'exit 2' HUP INT TERM
run_py checks/line.py input >"$build/parameters"
for engine in strips cells; do
 "$cxx" -std=c++17 -O3 -UNDEBUG "checks/$engine.cpp" -o "$build/$engine"
 "$build/$engine" <"$build/parameters" >"$build/$engine.out"
done
run_py checks/line.py check "$build"
echo 'PASS real length classification'
