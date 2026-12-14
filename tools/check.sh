#!/usr/bin/env bash
# The landing check: lint, format, types and tests (not marked slow) on all Python. Ends "check.sh: ok".
set -euo pipefail
cd "$(dirname "$0")/.."
tools/env.sh
sim/install_ccx.sh  # the pinned CalculiX solver for sim/ (built once, ~1 min; CI caches it)
py=.venv/bin/python
$py -m ruff check .
$py -m ruff format --check .
$py -m mypy .
rc=0
$py -m pytest -q -rA -m "not slow" || rc=$?
if [ "$rc" -ne 0 ] && [ "$rc" -ne 5 ]; then exit "$rc"; fi  # 5: no tests collected
echo "check.sh: ok"
