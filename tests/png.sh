#!/bin/bash
# tests/png.sh a.bmp [b.bmp ...] -> a.png ... (host ImageMagick)
for f in "$@"; do flatpak-spawn --host convert "$f" "${f%.bmp}.png"; done
