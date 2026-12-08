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
- `kindle/` – Skripte, die auf dem Kindle laufen (Shell, KUAL-Erweiterung)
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
- Jailbreak: durchgeführt (vom Nutzer)
- Renderer: fertig (Uhrzeit, Datum, Wetter Köln Rath/Heumar, Top-Meldung aus Zeit-Newsticker `newsfeed.zeit.de/news/index`)
- GitHub: Repo https://github.com/DerPaffi/kindle-dashboard (öffentlich), Pages aktiv, Workflow läuft alle 15 Min
- Bild-URL für den Kindle: https://derpaffi.github.io/kindle-dashboard/dashboard.png (steht in `kindle/dashboard/url.txt`)
- Kindle-Erweiterung `kindle/dashboard/` (KUAL-Menü, Shell-Skripte) vorbereitet, noch nicht auf dem Gerät getestet
- Offen: Ordner nach `/mnt/us/extensions/dashboard` kopieren, KUAL/FBInk prüfen, TLS-Zugriff und Drehrichtung testen
