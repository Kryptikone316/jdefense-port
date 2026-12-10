#!/bin/bash
# Lays out the folder that goes to ports/jdefense/ in TreeFrogUI_PortsCollection (everything except the source/
# submodule): stripped binary, run.sh, config.json, maps, skins, fonts, game.config, box art, notices and licences.
#   ./package.sh <output-dir>        (default: dist/jdefense)
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)
OUT=${1:-$ROOT/dist/jdefense}
HOST=${HOST:?set HOST to the Buildroot host directory (Codescape toolchain plus the SDL2 sysroot)}
TC=${TC:-$HOST/bin}
STRIP=${STRIP:-$TC/mips-mti-linux-gnu-strip}

bash "$ROOT/build_mips.sh" >/dev/null
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$ROOT/build/jdefense/jdefense.mipsel" "$OUT/jdefense.mipsel"
"$STRIP" "$OUT/jdefense.mipsel"
cp -a "$ROOT/build/jdefense/maps" "$ROOT/build/jdefense/skins" "$ROOT/build/jdefense/fonts" "$ROOT/build/jdefense/game.config" "$OUT/"
rm -f "$OUT/fonts/COPYING" "$OUT/fonts/LICENSE-DejaVu.txt"          # the licences live in licenses/
find "$OUT/skins" -name README.txt -delete                           # each skin's blurb is in the source repo
cp "$ROOT/boxart.png" "$OUT/boxart.png"
cp "$ROOT/package/run.sh" "$ROOT/package/config.json" "$ROOT/package/NOTICE.md" "$ROOT/package/README.txt" "$OUT/"
cp -a "$ROOT/package/licenses" "$OUT/licenses"
chmod +x "$OUT/run.sh" "$OUT/jdefense.mipsel"
echo "packaged $OUT ($(du -sb "$OUT" | cut -f1) bytes)"
sha256sum "$OUT/jdefense.mipsel"
