#!/bin/sh
# Name: Dashboard An/Aus
# Author: Kindle-Projekt
# Dauerbetrieb: Oberflaeche anhalten, alle 15 Min Bild laden und anzeigen.
# AUS: Kindle neu starten (Einschalttaste ca. 40 s halten).
URL="https://derpaffi.github.io/kindle-dashboard/dashboard.png"
INTERVALL=900   # Sekunden zwischen zwei Aktualisierungen
WLAN_AUS=1      # 1 = WLAN zwischen den Updates aus (spart Akku), 0 = WLAN bleibt an
PID=/tmp/dashboard.pid
BILD=/tmp/dashboard.png
LOG=/mnt/us/dashboard.log

# Laeuft die Schleife schon? Dann stoppen und Oberflaeche zurueckholen.
if [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null; then
  kill "$(cat "$PID")"; rm -f "$PID"
  lipc-set-prop com.lab126.powerd preventScreenSaver 0 2>/dev/null
  start framework 2>/dev/null
  echo "$(date '+%F %T') gestoppt" >> "$LOG"
  exit 0
fi

# Log nicht endlos wachsen lassen
[ -f "$LOG" ] && [ "$(wc -c < "$LOG")" -gt 100000 ] && : > "$LOG"

holen() {
  lipc-set-prop com.lab126.cmd wirelessEnable 1 2>/dev/null
  for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
    sleep 5
    curl -fsSL --max-time 30 -o "$BILD.neu" "$URL" && [ -s "$BILD.neu" ] && mv "$BILD.neu" "$BILD" && return 0
  done
  return 1
}

(
  trap '' HUP
  stop framework
  sleep 3
  lipc-set-prop com.lab126.powerd preventScreenSaver 1 2>/dev/null
  while true; do
    if holen; then
      eips -c; sleep 1; eips -g "$BILD" >> "$LOG" 2>&1
      echo "$(date '+%F %T') ok" >> "$LOG"
    else
      echo "$(date '+%F %T') Download fehlgeschlagen" >> "$LOG"
    fi
    [ "$WLAN_AUS" = "1" ] && lipc-set-prop com.lab126.cmd wirelessEnable 0 2>/dev/null
    sleep "$INTERVALL"
  done
) >/dev/null 2>&1 &
echo $! > "$PID"
echo "$(date '+%F %T') gestartet (WLAN_AUS=$WLAN_AUS)" >> "$LOG"
