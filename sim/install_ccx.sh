#!/usr/bin/env bash
# Builds the pinned CalculiX solver (ccx 2.22, SPOOLES 2.2, system ARPACK) into .tools/ccx (git-ignored).
# Usage: sim/install_ccx.sh   (idempotent; about 3 min on 8 cores the first time, then nothing).
# Needs: gcc, gfortran, make, wget, libarpack2-dev, libopenblas-dev (Debian/Ubuntu package names).
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD/.tools/ccx
bin=$root/bin/ccx
if [ -x "$bin" ] && [[ "$("$bin" -v 2>&1 || true)" == *"Version 2.22"* ]]; then exit 0; fi
if ! command -v gfortran >/dev/null || [ ! -e /usr/lib/"$(gcc -dumpmachine)"/libarpack.so ]; then
  sudo=""; [ "$(id -u)" -ne 0 ] && sudo=sudo
  $sudo apt-get update -qq
  $sudo apt-get install -y -qq gfortran libarpack2-dev libopenblas-dev make wget >/dev/null
fi
src=$root/src
rm -rf "$src"; mkdir -p "$src" "$root/bin"; cd "$src"
wget -q https://www.dhondt.de/ccx_2.22.src.tar.bz2 https://www.netlib.org/linalg/spooles/spooles.2.2.tgz
sha256sum -c - <<SUMS
3a94dcc775a31f570229734b341d6b06301ebdc759863df901c8b9bf1854c0bc  ccx_2.22.src.tar.bz2
a84559a0e987a1e423055ef4fdf3035d55b65bbe4bf915efaa1a35bef7f8c5dd  spooles.2.2.tgz
SUMS
mkdir SPOOLES.2.2; tar xzf spooles.2.2.tgz -C SPOOLES.2.2; tar xjf ccx_2.22.src.tar.bz2
jobs=$(( $(nproc) < 4 ? $(nproc) : 4 ))
(cd SPOOLES.2.2 && sed -i 's|^  CC = /usr/lang-4.0/bin/cc|  CC = gcc|' Make.inc &&
  sed -i 's|^  CFLAGS = \$(OPTLEVEL)$|  CFLAGS = $(OPTLEVEL) -w -fcommon -std=gnu89|' Make.inc &&
  make -s lib >/dev/null 2>&1)
cd CalculiX/ccx_2.22/src
make -s -j"$jobs" ccx_2.22 CC=gcc \
  CFLAGS="-w -O2 -fcommon -I $src/SPOOLES.2.2 -DARCH=Linux -DSPOOLES -DARPACK -DMATRIXSTORAGE -DNETWORKOUT" \
  FFLAGS="-w -O2 -fallow-argument-mismatch" \
  LIBS="$src/SPOOLES.2.2/spooles.a -larpack -lopenblas -lpthread -lm -lc" >/dev/null 2>&1
cp ccx_2.22 "$bin"
rm -rf "$src"
"$bin" -v 2>&1 | grep "Version 2.22" || true
