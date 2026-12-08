#!/bin/sh
. "$(dirname "$0")/lib.sh"
while true; do
  lipc-set-prop com.lab126.powerd preventScreenSaver 1 2>/dev/null
  wlan_an
  holen && zeigen
  sleep "$INTERVALL"
done
