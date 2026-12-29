#!/bin/sh
set -eu
cd "$(dirname "$0")"
py=${PYTHON:-python3}
cc=${CXX:-c++}
mode=${1:-core}
case "$mode" in
 core) set -- ;;
 all) set -- extra ;;
 *) echo "use sh replay.sh [core|all]"; exit 2 ;;
esac
"$py" -B manifest.py
"$py" -B checks/catalog.py
"$py" -B checks/controls.py
PYTHON="$py" CXX="$cc" sh six/replay.sh all
t=$(mktemp -d ./build.XXXXXXXX)
trap 'rm -rf "$t"' EXIT
"$cc" -O3 -std=c++17 -UNDEBUG checks/halves.cpp -o "$t/halves"
"$py" -B checks/mixed.py
"$py" -B checks/all.py "$t/halves" "$@"
echo "PASS DepthTwo $mode"
