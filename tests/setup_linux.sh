#!/bin/bash
# Makes a fresh Linux machine ready for tests/run_all.py: builds the Snes9x core the tests drive (public source, fixed version: saved states need the same one).
# Needs git, make, g++, python3 (3.12 or newer is safest) and node. Can be started again if it stops.
set -e
cd "$(dirname "$0")/.."; ROOT=$PWD; V=af870e0; SRC=${SNES9X_SRC:-$ROOT/../snes9x}
for t in git make g++ python3 node; do command -v $t >/dev/null || { echo "missing: $t"; exit 1; }; done
if [ ! -f toolchain/snes9x/snes9x_libretro.so ]; then
  [ -d "$SRC/.git" ] || git clone -q https://github.com/libretro/snes9x "$SRC"
  git -C "$SRC" checkout -q $V
  make -C "$SRC/libretro" -j"$(nproc)" > "$ROOT/../snes9x_build.log" 2>&1 || { tail -20 "$ROOT/../snes9x_build.log"; exit 1; }
  mkdir -p toolchain/snes9x; cp "$SRC/libretro/snes9x_libretro.so" toolchain/snes9x/
fi
grep -a -q $V toolchain/snes9x/snes9x_libretro.so || { echo "the core is not version $V"; exit 1; }
if [ -f toolchain/mesen/mesenh-fast ]; then chmod +x toolchain/mesen/mesenh-fast; fi      # CORE=mesen MESENH=toolchain/mesen/mesenh-fast (tests/emu_mesen.py)
if [ -f KIT.sha256 ]; then sha256sum -c --quiet KIT.sha256; fi
python3 -I -X utf8 tests/run_all.py --only scripts texts title save battle > work/smoke.txt 2>&1 || { cat work/smoke.txt; echo "not ready: the first five tests must pass"; exit 1; }
cp work/smoke.txt work/smoke_ok.txt; echo "ready: ROM $(python3 -c 'import zlib;print("%08X"%zlib.crc32(open("build/rooms.sfc","rb").read()))')"
