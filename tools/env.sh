#!/usr/bin/env bash
# Makes the git-ignored environment .venv and installs the pinned requirements into it.
# Usage: tools/env.sh [science]   (dev tools always; science adds numpy and scipy)
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -x .venv/bin/python ]; then python3 -m venv .venv; fi
files=(requirements-dev.txt)
if [ "${1:-}" = science ]; then files+=(requirements-science.txt); fi
for f in "${files[@]}"; do
  stamp=".venv/.stamp-$f"
  want=$(sha256sum "$f" | cut -d' ' -f1)
  if [ "$(cat "$stamp" 2>/dev/null || true)" != "$want" ]; then
    .venv/bin/python -m pip install -q --disable-pip-version-check -r "$f"
    echo "$want" > "$stamp"
  fi
done
