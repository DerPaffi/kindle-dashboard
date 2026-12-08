#!/bin/sh
# Name: Dashboard Test
# Author: Kindle-Projekt
# Laedt das Bild, haelt die Kindle-Oberflaeche 60 s an und zeigt das Bild. Danach startet alles wieder.
URL="https://derpaffi.github.io/kindle-dashboard/dashboard.png"
BILD=/tmp/dashboard.png
LOG=/mnt/us/dashboard.log

{
  echo "=== $(date '+%F %T') Test mit stop framework"
  lipc-set-prop com.lab126.cmd wirelessEnable 1 2>/dev/null
  ok=1
  for i in 1 2 3 4 5 6 7 8; do
    sleep 5
    curl -fsSL --max-time 30 -o "$BILD" "$URL" && ok=0 && break
    echo "Versuch $i fehlgeschlagen"
  done
  echo "Download: $ok"; ls -l "$BILD"
  if [ $ok -eq 0 ]; then
    stop framework
    sleep 3
    eips -c; sleep 1
    eips -g "$BILD"; echo "eips Rueckgabe: $?"
    sleep 60
    start framework
    echo "framework wieder gestartet"
  fi
} >> "$LOG" 2>&1
