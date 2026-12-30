#!/bin/sh
set -eu
cd "$(dirname "$0")"
py=${PYTHON:-python3}
"$py" -B -c 'import sys; assert __debug__ and sys.version_info >= (3,10)'
"$py" -B manifest.py
"$py" -B -u checks/replay.py
