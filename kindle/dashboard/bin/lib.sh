#!/bin/sh
# Gemeinsame Funktionen. Pfade ggf. an dein Gerät anpassen.
DIR="$(cd "$(dirname "$0")/.." && pwd)"
URL="$(head -n 1 "$DIR/url.txt")"
BILD=/tmp/dashboard.png
INTERVALL=900   # Sekunden zwischen zwei Aktualisierungen
LOG="$DIR/dashboard.log"

# FBInk suchen (je nach Installation an unterschiedlichen Orten)
FBINK=""
for p in /mnt/us/libkh/bin/fbink /mnt/us/koreader/fbink /usr/bin/fbink /mnt/us/extensions/MRInstaller/bin/fbink; do
  [ -x "$p" ] && FBINK="$p" && break
done

log() { echo "$(date '+%F %T') $*" >> "$LOG"; }

holen() {
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL --max-time 30 -o "$BILD.neu" "$URL"
  else
    wget -q -T 30 -O "$BILD.neu" "$URL"
  fi
  if [ $? -eq 0 ] && [ -s "$BILD.neu" ]; then
    mv "$BILD.neu" "$BILD"
    return 0
  fi
  log "Download fehlgeschlagen: $URL"
  return 1
}

zeigen() {
  [ -n "$FBINK" ] || { log "FBInk nicht gefunden"; return 1; }
  "$FBINK" -c -f -g file="$BILD",w=758,h=1024 >> "$LOG" 2>&1
}

wlan_an() {
  lipc-set-prop com.lab126.cmd wirelessEnable 1 2>/dev/null
}
