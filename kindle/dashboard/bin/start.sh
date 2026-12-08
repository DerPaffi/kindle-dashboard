#!/bin/sh
. "$(dirname "$0")/lib.sh"
[ -f /tmp/dashboard.pid ] && kill "$(cat /tmp/dashboard.pid)" 2>/dev/null
stop framework 2>/dev/null          # Kindle-Oberfläche stoppen, damit sie das Bild nicht überschreibt
nohup sh "$DIR/bin/loop.sh" >/dev/null 2>&1 &
echo $! > /tmp/dashboard.pid
