#!/bin/bash
# Runs the built game headless under QEMU on the host: tests/q.sh [game args...]
# Run from anywhere; the working directory is build/jdefense (maps, skins, fonts live there).
ROOT=$(cd "$(dirname "$0")/.." && pwd)
HOST=${HOST:?set HOST to the Buildroot host directory (Codescape toolchain plus the SDL2 sysroot)}
FW=${FW:?set FW to the folder holding the device libSDL2_ttf.so}
SYS=$($HOST/bin/mips-mti-linux-gnu-gcc -EL -print-sysroot)
LIBS=$HOST/mipsel-buildroot-linux-gnu/sysroot/usr/lib:$FW:$HOST/mipsel-buildroot-linux-gnu/sysroot/lib
JD=${JD_DIR:-$ROOT/build/jdefense}
cd "$JD" || exit 1
exec flatpak-spawn --host env LD_LIBRARY_PATH=$LIBS QEMU_CPU=74Kf \
    /usr/bin/qemu-mipsel-static -L "$SYS" "$JD/jdefense.mipsel" "$@" 2>&1 | grep -v "libpng warning"
