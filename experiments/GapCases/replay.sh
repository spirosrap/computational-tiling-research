#!/bin/sh
set -eu
cd "$(dirname "$0")"
py=${PYTHON:-python3}
cc=${CXX:-c++}
"$py" -B manifest.py
case "${1:-seed}" in
 seed) set -- ;;
 all)
  t=$(mktemp -d ./build.XXXXXXXX)
  trap 'rm -rf "$t"' EXIT
  "$cc" -O3 -std=c++17 -UNDEBUG checks/halves.cpp -o "$t/halves"
  set -- "$t/halves" ;;
 *) echo "use sh replay.sh [seed|all]"; exit 2 ;;
esac
"$py" -B checks/six.py source
"$py" -B checks/edges.py
"$py" -B checks/doors.py "$@"
"$py" -B checks/controls.py
echo "PASS GapCases"
