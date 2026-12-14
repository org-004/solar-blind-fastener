#!/usr/bin/env bash
# Builds the pinned CalculiX solver (ccx 2.22, ARPACK and OpenBLAS from apt) into .tools/ (git-ignored). The
# binaries link ARPACK, OpenBLAS and the Fortran runtime statically, so they need no apt package to run and CI
# can cache them alone.
# Usage: sim/install_ccx.sh        the default solver, PaStiX (the CalculiX author's fork, pinned to a git
#                                  commit, CPU only, no PaRSEC/CUDA) into .tools/ccx; ~10 min the first
#                                  time (idempotent), see sim/README.md. Extra apt packages: cmake, git,
#                                  libhwloc-dev, libudev-dev, libscotch-dev, liblapacke-dev, python3, pkg-config.
#                                  (`pastix` is the same.)
#        sim/install_ccx.sh spooles  the SPOOLES 2.2 build (single-threaded) into .tools/ccx-spooles: the explicit
#                                  fallback, CCX_SOLVER=spooles at run time; ~1 min.
#        sim/install_ccx.sh fast   the same sources with SPOOLES at -O3 and its multi-threaded solver
#                                  (-DUSE_MT=1) into .tools/ccx-fast; opt-in at run time, see sim/README.md.
# Needs to build: gcc, gfortran, make, wget, libarpack2-dev, libopenblas-dev (Debian/Ubuntu names;
# versions used are in sim/README.md and written to .tools/ccx/BUILT_WITH).
set -euo pipefail
cd "$(dirname "$0")/.."
variant=${1:-default}
case "$variant" in default|pastix) variant=pastix; root=$PWD/.tools/ccx ;; spooles) root=$PWD/.tools/ccx-spooles ;;
  fast) root=$PWD/.tools/ccx-fast ;;
  *) echo "usage: $0 [spooles|fast|pastix]" >&2; exit 2 ;; esac
bin=$root/bin/ccx
want=""; [ "$variant" = pastix ] && want=PaStiX4CalculiX  # an older SPOOLES-only .tools/ccx is rebuilt
if [ -x "$bin" ] && [[ "$("$bin" -v 2>&1 || true)" == *"Version 2.22"* ]] && { [ -z "$want" ] || grep -qs "$want" "$root/BUILT_WITH"; }; then exit 0; fi
if ! command -v gfortran >/dev/null || [ ! -e /usr/lib/"$(gcc -dumpmachine)"/libarpack.so ]; then
  sudo=""; [ "$(id -u)" -ne 0 ] && sudo=sudo
  $sudo apt-get update -qq
  $sudo apt-get install -y -qq gfortran libarpack2-dev libopenblas-dev make wget >/dev/null
fi
if [ "$variant" = pastix ] && { ! command -v cmake >/dev/null || [ ! -e /usr/lib/"$(gcc -dumpmachine)"/libudev.so ]; }; then
  sudo=""; [ "$(id -u)" -ne 0 ] && sudo=sudo
  $sudo apt-get update -qq
  $sudo apt-get install -y -qq cmake git libhwloc-dev libudev-dev libscotch-dev liblapacke-dev python3 pkg-config >/dev/null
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
if [ "$variant" = pastix ]; then  # SPOOLES stays in the binary (other solvers, the default when SOLVER= is not given)
  sed -i 's|^  OPTLEVEL = -O$|  OPTLEVEL = -O3|' SPOOLES.2.2/Make.inc
fi
if [ "$variant" = fast ]; then  # -O3 (the stock -O is 1.2x slower) and the threaded factor/solve
  sed -i 's|^  OPTLEVEL = -O$|  OPTLEVEL = -O3|' SPOOLES.2.2/Make.inc; mt_flag="-DUSE_MT=1"; mt_lib=$src/SPOOLES.2.2/MT/src/spoolesMT.a
fi
(cd SPOOLES.2.2 && sed -i 's|^  CC = /usr/lang-4.0/bin/cc|  CC = gcc|' Make.inc &&
  sed -i 's|^  CFLAGS = \$(OPTLEVEL)$|  CFLAGS = $(OPTLEVEL) -w -fcommon -std=gnu89|' Make.inc &&
  make -s lib >/dev/null 2>&1)
if [ -n "$mt_flag" ]; then (cd SPOOLES.2.2/MT/src && make -s >/dev/null 2>&1); fi
lib=/usr/lib/$(gcc -dumpmachine)
px_flag=""; px_lib=""; px_tail=""; fc_rpath=""
if [ "$variant" = pastix ]; then
  # PaStiX4CalculiX (Guido Dhondt's fork; ccx 2.22 needs its API, upstream PaStiX 6.3 lacks pastixResetSteps etc.).
  # Its tree assumes CUDA and PaRSEC and an older Python: build it CPU-only with empty stand-in headers and two
  # one-line fixes to its code generator (the `imp` module is gone, '\s*' in a replacement string is an error).
  px_commit=d6b493bc431ecf860b3578a2ee6a25f392eb44be
  git clone -q https://github.com/Dhondtguido/PaStiX4CalculiX "$src/px"
  git -C "$src/px" checkout -q "$px_commit"
  px=$src/px; stubs=$src/stubs; mkdir -p "$stubs/parsec/utils" "$stubs/parsec/devices/cuda"
  cat > "$stubs/cuda_stub.h" <<'STUB'
#ifndef CUDA_STUB_H
#define CUDA_STUB_H
typedef void *cublasHandle_t; typedef int cublasStatus_t; typedef void *cudaStream_t; typedef int cudaError_t;
typedef void *CUdeviceptr;
typedef struct { float x, y; } cuFloatComplex; typedef struct { double x, y; } cuDoubleComplex;
typedef struct gpu_device_s gpu_device_t;
static inline int cudaFree(void *p) { (void)p; return 0; }
#endif
STUB
  for f in cuda_runtime.h cuda_runtime_api.h cublas_v2.h cuda.h parsec.h parsec/data.h parsec/data_distribution.h \
           parsec/utils/zone_malloc.h parsec/devices/cuda/dev_cuda.h; do echo '#include "cuda_stub.h"' > "$stubs/$f"; done
  gen=$px/cmake_modules/morse_cmake/modules/precision_generator
  # Its CMakeLists hard-codes -march=native: a binary built (and cached by CI) on one CPU then dies with SIGILL
  # (ccx rc -4) on a runner whose CPU lacks those instructions. Dropped, so the cached binary runs on any CPU.
  sed -i 's|^add_subdirectory(test)|#&|; s|^add_subdirectory(example)|#&|; s| -march=native||' "$px/CMakeLists.txt"
  ! grep -q -- '-march=native' "$px/CMakeLists.txt" || { echo "install_ccx.sh: -march=native still in PaStiX" >&2; exit 1; }
  sed -i 's|^import imp;|pass|' "$gen/genDependencies.py"
  sed -i "s|^\( *\)replace = replace.replace('\\\\\*','\*');|&\n\1replace = replace.replace('\\\\s\*',' ');|" "$gen/genDependencies.py" "$gen/Conversion.py"
  mkdir "$px/build"
  fail() { echo "install_ccx.sh: $1 failed, last lines of its log:" >&2; tail -n 40 "$src/$2.log" >&2; exit 1; }
  (cd "$px/build" && PYTHONWARNINGS=ignore cmake .. -DCMAKE_INSTALL_PREFIX="$src/pxinst" -DCMAKE_BUILD_TYPE=Release \
    -DPASTIX_WITH_PARSEC=OFF -DPASTIX_WITH_CUDA=OFF -DPASTIX_WITH_MPI=OFF -DPASTIX_ORDERING_SCOTCH=ON \
    -DBUILD_SHARED_LIBS=OFF -DPASTIX_INT64=OFF -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_C_FLAGS="-fopenmp -fcommon -w -I$stubs") >"$src/cmake.log" 2>&1 || fail cmake cmake
  (cd "$px/build" && PYTHONWARNINGS=ignore make -s -j"$(nproc)" && make -s install) >"$src/pxmake.log" 2>&1 || fail "PaStiX make" pxmake
  static_lib() {  # Debian keeps the static libraries in $lib; Ubuntu 26.04 has no static libscotch: its shared
    local f  # libraries are copied next to the binary (.tools/ccx/lib, found by rpath) so that CI can cache them
    for f in "$lib/lib$1.a" $(find /usr/lib /usr/local/lib -name "lib$1.a" 2>/dev/null | sort); do
      [ -e "$f" ] && { echo "$f"; return; }
    done
    f=$(readlink -f "$lib/lib$1.so")
    [ -e "$f" ] || { echo "install_ccx.sh: no static or shared lib$1 found" >&2; return 1; }
    local sn; sn=$(readelf -d "$f" | sed -n 's/.*SONAME.*\[\(.*\)\]/\1/p')
    mkdir -p "$root/lib"; cp "$f" "$root/lib/$sn"; echo "$root/lib/$sn"
  }
  deps=""; for n in scotch scotcherrexit scotcherr hwloc lapacke; do deps="$deps $(static_lib $n)" || exit 1; done
  if [ -d "$root/lib" ]; then  # the shared libraries SCOTCH itself needs
    for so in "$root"/lib/*.so*; do  # (by soname, so that the cached copies are the ones found)
      while read -r name path; do [ -e "$root/lib/$name" ] || cp "$path" "$root/lib/$name"; done \
        < <(ldd "$so" | awk '/scotch/ && $3 ~ /^\// {print $1, $3}')
    done
    fc_rpath=" -Wl,--disable-new-dtags,-rpath,'\$\$ORIGIN/../lib'"
  fi
  px_lib="$src/pxinst/lib/libpastix.a $src/pxinst/lib/libpastix_kernels.a $src/pxinst/lib/libspm.a $deps"
  gomp=$(gcc -print-file-name=libgomp.a)
  px_flag="-DPASTIX -I$src/pxinst/include -Wno-error=implicit-function-declaration -Wno-error=incompatible-pointer-types"
  px_tail="$gomp -lz -ldl -ludev"
fi
cd CalculiX/ccx_2.22/src
make -s -j"$jobs" ccx_2.22 CC=gcc FC="gfortran -static-libgfortran -static-libgcc${fc_rpath:-}" \
  CFLAGS="-w -O2 -fcommon -I $src/SPOOLES.2.2 -DARCH=Linux -DSPOOLES -DARPACK -DMATRIXSTORAGE -DNETWORKOUT $mt_flag $px_flag" \
  FFLAGS="-w -O2 -fallow-argument-mismatch" \
  LIBS="$mt_lib $src/SPOOLES.2.2/spooles.a $px_lib $lib/libarpack.a $lib/libopenblas.a $px_tail -lpthread -lm -lc" \
  >"$src/ccxmake.log" 2>&1 || { echo "install_ccx.sh: ccx make failed:" >&2; tail -n 40 "$src/ccxmake.log" >&2; exit 1; }
cp ccx_2.22 "$bin"
{ dpkg-query -W -f='${Package} ${Version}\n' gcc gfortran libarpack2-dev libopenblas-dev 2>/dev/null || true
  if [ "$variant" = pastix ]; then
    dpkg-query -W -f='${Package} ${Version}\n' cmake libscotch-dev libhwloc-dev liblapacke-dev libudev-dev 2>/dev/null || true
    echo "PaStiX4CalculiX $px_commit"
  fi
  echo "$(gcc -dumpmachine) $(gcc -dumpfullversion)"; } > "$root/BUILT_WITH"
rm -rf "$src"; cat "$root/BUILT_WITH"
"$bin" -v 2>&1 | grep "Version 2.22" || true
