"""Rendert das Kindle-Dashboard (758x1024, Graustufen) nach output/dashboard.png."""
import json
import xml.etree.ElementTree as ET
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
B, H = 758, 1024      # Display des Kindle (Hochformat)
Q_B, Q_H = 1024, 758  # Querformat-Layout
FONTS = Path("C:/Windows/Fonts")

WOCHENTAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
          "September", "Oktober", "November", "Dezember"]
WETTER = {0: "Klar", 1: "Überwiegend klar", 2: "Teils bewölkt", 3: "Bedeckt",
          45: "Nebel", 48: "Reifnebel", 51: "Nieselregen", 53: "Nieselregen", 55: "Nieselregen",
          61: "Leichter Regen", 63: "Regen", 65: "Starker Regen", 71: "Leichter Schnee",
          73: "Schnee", 75: "Starker Schnee", 80: "Schauer", 81: "Schauer", 82: "Starke Schauer",
          95: "Gewitter", 96: "Gewitter mit Hagel", 99: "Gewitter mit Hagel"}


# Segoe UI (Windows) mit DejaVu als Ersatz für Linux (z. B. GitHub-Runner)
LINUX_FONTS = Path("/usr/share/fonts/truetype/dejavu")
ERSATZ = {"segoeui.ttf": "DejaVuSans.ttf", "segoeuib.ttf": "DejaVuSans-Bold.ttf"}


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    for pfad in (FONTS / name, LINUX_FONTS / ERSATZ.get(name, name)):
        try:
            return ImageFont.truetype(str(pfad), size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def lade_wetter(cfg: dict) -> dict | None:
    try:
        r = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": cfg["breitengrad"], "longitude": cfg["laengengrad"],
                "timezone": cfg["zeitzone"], "forecast_days": 4,
                "current": "temperature_2m,weather_code",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min",
            },
            timeout=10,
        )
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        return None


def mitte(d: ImageDraw.ImageDraw, y: int, text: str, f, fill=0, x0: int = 0, x1: int = B):
    w = d.textlength(text, font=f)
    d.text((x0 + (x1 - x0 - w) / 2, y), text, font=f, fill=fill)


def lade_schlagzeile(cfg: dict) -> str | None:
    """Erste Meldung aus dem RSS-Feed (Standard: Zeit-Newsticker, überwiegend dpa)."""
    url = cfg.get("nachrichten_feed", "https://newsfeed.zeit.de/news/index")
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        titel = ET.fromstring(r.content).findtext(".//item/title")
        if not titel:
            return None
        titel = titel.strip()
        kopf, sep, rest = titel.partition(": ")
        if sep and rest.startswith(kopf + ": "):  # doppeltes Präfix entfernen
            titel = rest
        return titel
    except (requests.RequestException, ET.ParseError):
        return None


def umbrechen(d: ImageDraw.ImageDraw, text: str, f, breite: int, max_zeilen: int) -> list[str]:
    zeilen, aktuell = [], ""
    for wort in text.split():
        probe = f"{aktuell} {wort}".strip()
        if d.textlength(probe, font=f) <= breite:
            aktuell = probe
        else:
            zeilen.append(aktuell)
            aktuell = wort
    zeilen.append(aktuell)
    if len(zeilen) > max_zeilen:
        zeilen = zeilen[:max_zeilen]
        zeilen[-1] = zeilen[-1].rstrip(" .,;:") + " …"
    return zeilen


def render(cfg: dict) -> Image.Image:
    """Querformat 1024x758 (Vorschau)."""
    img = Image.new("L", (Q_B, Q_H), 255)
    d = ImageDraw.Draw(img)
    jetzt = datetime.now(ZoneInfo(cfg.get("zeitzone", "Europe/Berlin")))
    L0, L1 = 40, 480        # linke Spalte
    R0, R1 = 530, Q_B - 40  # rechte Spalte

    mitte(d, 15, WOCHENTAGE[jetzt.weekday()], font("segoeuib.ttf", 92), x0=L0, x1=L1)
    mitte(d, 125, f"{jetzt.day}. {MONATE[jetzt.month - 1]} {jetzt.year}", font("segoeui.ttf", 42),
          x0=L0, x1=L1)
    d.line([(L0, 195), (L1, 195)], fill=0, width=3)

    w = lade_wetter(cfg)
    if w:
        akt = w["current"]
        mitte(d, 205, cfg["ort"], font("segoeui.ttf", 30), x0=L0, x1=L1)
        mitte(d, 232, f"{round(akt['temperature_2m'])}°", font("segoeuib.ttf", 150), x0=L0, x1=L1)
        mitte(d, 395, WETTER.get(akt["weather_code"], "–"), font("segoeui.ttf", 38), x0=L0, x1=L1)

        d.line([(500, 30), (500, 440)], fill=0, width=2)
        tage = w["daily"]
        for i in range(1, 4):
            y = 25 + (i - 1) * 138
            dt = datetime.fromisoformat(tage["time"][i])
            d.text((R0, y), WOCHENTAGE[dt.weekday()], font=font("segoeuib.ttf", 40), fill=0)
            t = f"{round(tage['temperature_2m_max'][i])}° / {round(tage['temperature_2m_min'][i])}°"
            f = font("segoeui.ttf", 40)
            d.text((R1 - d.textlength(t, font=f), y), t, font=f, fill=0)
            d.text((R0, y + 55), WETTER.get(tage["weather_code"][i], "–"),
                   font=font("segoeui.ttf", 30), fill=60)
            if i < 3:
                d.line([(R0, y + 112), (R1, y + 112)], fill=150, width=1)
    else:
        mitte(d, 300, "Wetter nicht verfügbar", font("segoeui.ttf", 36), fill=90, x0=L0, x1=L1)

    d.line([(40, 470), (Q_B - 40, 470)], fill=0, width=3)
    d.text((40, 485), "TOP-MELDUNG", font=font("segoeuib.ttf", 26), fill=90)
    schlagzeile = lade_schlagzeile(cfg)
    if schlagzeile:
        f = font("segoeuib.ttf", 46)
        for n, zeile in enumerate(umbrechen(d, schlagzeile, f, Q_B - 80, 3)):
            d.text((40, 525 + n * 62), zeile, font=f, fill=0)
    else:
        d.text((40, 525), "Keine Nachrichten verfügbar", font=font("segoeui.ttf", 34), fill=90)

    d.text((Q_B - 40 - d.textlength(f"Stand {jetzt.strftime('%H:%M')}", font=font("segoeui.ttf", 20)), 725),
           f"Stand {jetzt.strftime('%H:%M')}", font=font("segoeui.ttf", 20), fill=110)
    return img


def main() -> None:
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    quer = render(cfg)
    quer.save(out / "vorschau.png")  # so sieht man es am Kindle
    # Kindle-Framebuffer ist Hochformat: Bild drehen. 90 = Kindle im Uhrzeigersinn gedreht.
    quer.rotate(cfg.get("drehung", 90), expand=True).save(out / "dashboard.png")
    print(f"Geschrieben: {out / 'dashboard.png'} (+ vorschau.png)")


if __name__ == "__main__":
    main()
