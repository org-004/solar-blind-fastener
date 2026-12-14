#!/usr/bin/env bash
# Builds the pinned CalculiX solver (ccx 2.22, SPOOLES 2.2 (single-threaded: see sim/README.md), ARPACK and
# OpenBLAS from apt) into .tools/ccx (git-ignored). The binary links ARPACK, OpenBLAS and the Fortran
# runtime statically, so it needs no apt package to run and CI can cache .tools/ccx alone.
# Usage: sim/install_ccx.sh        (idempotent; about 1 min the first time, then nothing).
#        sim/install_ccx.sh fast   the same sources with SPOOLES at -O3 and its multi-threaded solver
#                                  (-DUSE_MT=1) into .tools/ccx-fast; opt-in at run time, see sim/README.md.
# Needs to build: gcc, gfortran, make, wget, libarpack2-dev, libopenblas-dev (Debian/Ubuntu names;
# versions used are in sim/README.md and written to .tools/ccx/BUILT_WITH).
set -euo pipefail
cd "$(dirname "$0")/.."
variant=${1:-default}
case "$variant" in default) root=$PWD/.tools/ccx ;; fast) root=$PWD/.tools/ccx-fast ;;
  *) echo "usage: $0 [fast]" >&2; exit 2 ;; esac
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
mt_flag=""; mt_lib=""
if [ "$variant" = fast ]; then  # -O3 (the stock -O is 1.2x slower) and the threaded factor/solve
  sed -i 's|^  OPTLEVEL = -O$|  OPTLEVEL = -O3|' SPOOLES.2.2/Make.inc; mt_flag="-DUSE_MT=1"; mt_lib=$src/SPOOLES.2.2/MT/src/spoolesMT.a
fi
(cd SPOOLES.2.2 && sed -i 's|^  CC = /usr/lang-4.0/bin/cc|  CC = gcc|' Make.inc &&
  sed -i 's|^  CFLAGS = \$(OPTLEVEL)$|  CFLAGS = $(OPTLEVEL) -w -fcommon -std=gnu89|' Make.inc &&
  make -s lib >/dev/null 2>&1)
if [ -n "$mt_flag" ]; then (cd SPOOLES.2.2/MT/src && make -s >/dev/null 2>&1); fi
cd CalculiX/ccx_2.22/src
lib=/usr/lib/$(gcc -dumpmachine)
make -s -j"$jobs" ccx_2.22 CC=gcc FC="gfortran -static-libgfortran -static-libgcc" \
  CFLAGS="-w -O2 -fcommon -I $src/SPOOLES.2.2 -DARCH=Linux -DSPOOLES -DARPACK -DMATRIXSTORAGE -DNETWORKOUT $mt_flag" \
  FFLAGS="-w -O2 -fallow-argument-mismatch" \
  LIBS="$mt_lib $src/SPOOLES.2.2/spooles.a $lib/libarpack.a $lib/libopenblas.a -lpthread -lm -lc" >/dev/null 2>&1
cp ccx_2.22 "$bin"
{ dpkg-query -W -f='${Package} ${Version}\n' gcc gfortran libarpack2-dev libopenblas-dev 2>/dev/null || true
  echo "$(gcc -dumpmachine) $(gcc -dumpfullversion)"; } > "$root/BUILT_WITH"
rm -rf "$src"; cat "$root/BUILT_WITH"
"$bin" -v 2>&1 | grep "Version 2.22" || true
