#!/bin/sh
set -u

PORT_DIR=/mnt/sdcard/roms/ports/jdefense
cd "$PORT_DIR"
rm -f /mnt/sdcard/cubegm/port_error.txt
export LD_LIBRARY_PATH=/mnt/sdcard/cubegm/lib:/mnt/sdcard/cubegm/usr/lib:${LD_LIBRARY_PATH:-}

# The game reads maps/, skins/, fonts/ and game.config from this folder and keeps the map and skin you chose and your
# best wave per map in native-options.cfg here. Nothing to parse in this script.

# The frames go to the device's display driver directly; SDL only needs to start.
export SDL_VIDEODRIVER=dummy
export SDL_AUDIODRIVER=dummy

# Output goes to log.txt in the port folder, with an exit code line. The last run's log is kept as log.previous.txt.
[ -f log.txt ] && mv -f log.txt log.previous.txt
rc=0
"$PORT_DIR/jdefense.mipsel" < /dev/null > log.txt 2>&1 || rc=$?
echo "EXIT CODE: $rc" >> log.txt
exit "$rc"
