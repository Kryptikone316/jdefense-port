#!/bin/sh
set -u
cd "$(dirname "$0")" || exit 1
export LD_LIBRARY_PATH="$(pwd):/mnt/sdcard/cubegm/lib:/mnt/sdcard/cubegm/usr/lib:/usr/lib:${LD_LIBRARY_PATH:-}"
rc=0
if [ -f log.txt ]; then cp -p log.txt log.previous.txt 2>/dev/null || :; fi
./jdefense.mipsel > log.txt 2>&1 || rc=$?
echo "EXIT CODE: $rc" >> log.txt
exit "$rc"
