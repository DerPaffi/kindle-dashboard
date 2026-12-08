# Kindle-Dashboard

Altes Kindle Paperwhite (E-Ink) als Dauer-Dashboard: Ein Python-Skript rendert ein Graustufenbild, der Kindle holt es per WLAN und zeigt es an.

## Gerät
- Kindle Paperwhite, 6. Generation (PW2, 2013), Seriennummer beginnt mit `90D4`
- Firmware 5.12.2.2 (nicht aktualisieren, sonst geht der Jailbreak verloren)
- Display 758 x 1024 Pixel (Framebuffer im Hochformat), 8-Bit-Graustufen
- Dashboard wird im Querformat (1024x758) entworfen und für den Kindle um 90° gedreht (`drehung` in config.json: 90 = Kindle im Uhrzeigersinn gedreht, 270 = dagegen)

## Aufbau
- `dashboard/` – Python-Code (Renderer, Datenquellen)
- `config.json` – Ort, Anzeigeoptionen (nicht im Git, wenn Zugangsdaten enthalten sind)
- `output/dashboard.png` – gedrehtes Bild (758x1024), wird vom Kindle abgeholt
- `output/vorschau.png` – Querformat-Vorschau (1024x758), nur zum Ansehen
- `kindle/scriptlets/` – Shell-Skripte, die auf dem Kindle in `documents/` liegen
- `.venv/` – virtuelle Umgebung (Pillow, requests)

## Befehle
- Bild erzeugen: `.venv\Scripts\python -m dashboard.render`
- Abhängigkeiten: `.venv\Scripts\python -m pip install -r requirements.txt`

## Regeln
- Layout 1024x758 quer; Kindle-Datei immer exakt 758x1024, Modus `L` (Graustufen), PNG ohne Alpha.
- Große, kontrastreiche Schrift; keine feinen Linien oder Farbverläufe (E-Ink).
- Nur Datenquellen ohne API-Key bevorzugen (z. B. Open-Meteo für Wetter).
- Sprache der Anzeige und Kommentare: Deutsch.
- Keine Zugangsdaten in Dateien im Projekt, die ins Git gehen.

## Stand
- Jailbreak per WinterBreak (vom Nutzer); KUAL ist dort veraltet, Programme laufen als Scriptlets (.sh in `documents/`) und per KPM (`;kpm install …` in der Suchleiste). KOReader ist installiert.
- Renderer fertig: Querformat, Datum, Wetter Köln Rath/Heumar, Top-Meldung aus Zeit-Newsticker (`newsfeed.zeit.de/news/index`). Keine Uhrzeit im Bild.
- GitHub: https://github.com/DerPaffi/kindle-dashboard (öffentlich), Pages aktiv, Workflow alle 15 Min
- Bild-URL: https://derpaffi.github.io/kindle-dashboard/dashboard.png (fest in den Scriptlets)
- Kindle läuft im Dauerbetrieb mit `kindle/scriptlets/Dashboard_AnAus.sh` (vom Nutzer bestätigt)

## Erkenntnisse vom Gerät
- Anzeige per `eips -g` (stock). Das FBInk von KOReader hat KEINE Bildunterstützung.
- Die Kindle-Oberfläche überzeichnet das Bild, daher `stop framework` im Dauerbetrieb.
- Beenden: Kindle neu starten (Einschalttaste ca. 40 s), da die Oberfläche angehalten ist.
- Download per HTTPS (curl) funktioniert; WLAN braucht nach dem Einschalten einige Sekunden, daher Wiederholungen.
- Log auf dem Kindle: `dashboard.log` im Hauptordner. `WLAN_AUS=1` im Skript schaltet WLAN zwischen den Updates aus.
