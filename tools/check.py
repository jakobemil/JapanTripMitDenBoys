#!/usr/bin/env python3
"""Prüft trip.json auf Tippfehler und kaputte Verweise.

Aufruf im Repo-Ordner:  python3 tools/check.py
"""
import json
import sys
from pathlib import Path

ARTEN = {"arr", "fl", "car", "loc", "tr", "sk", "dep"}
LABELS = {"l", "r", "t", "b"}

path = Path(__file__).resolve().parent.parent / "trip.json"
try:
    T = json.loads(path.read_text(encoding="utf-8"))
except json.JSONDecodeError as e:
    sys.exit(f"trip.json ist kein gültiges JSON: Zeile {e.lineno}, Spalte {e.colno}: {e.msg}")

fehler, warn = [], []
orte, tage, hotels = T.get("orte", {}), T.get("tage", []), T.get("hotels", [])

for k, o in orte.items():
    for f in ("jp", "name", "lat", "lon"):
        if f not in o:
            fehler.append(f"Ort {k}: Feld '{f}' fehlt")
    if not (30 < o.get("lat", 0) < 46 and 128 < o.get("lon", 0) < 146):
        fehler.append(f"Ort {k}: Koordinaten liegen nicht in Japan ({o.get('lat')}, {o.get('lon')})")
    if o.get("label", "r") not in LABELS:
        fehler.append(f"Ort {k}: label muss l, r, t oder b sein")
    for c in ("kultur", "essen", "trinken"):
        for x in o.get(c, []):
            if not x.get("text"):
                fehler.append(f"Ort {k}/{c}: Eintrag ohne text")
            if not x.get("maps"):
                warn.append(f"Ort {k}/{c}: '{x.get('text', '')[:40]}' ohne maps-Suchbegriff")

prev = None
for t in tage:
    n = t.get("tag")
    if prev is not None and n != prev + 1:
        warn.append(f"Tag {n}: folgt nicht direkt auf Tag {prev}")
    prev = n
    if t.get("art") not in ARTEN:
        fehler.append(f"Tag {n}: art '{t.get('art')}' unbekannt, erlaubt: {', '.join(sorted(ARTEN))}")
    for s in t.get("stopps", []):
        if s not in orte:
            fehler.append(f"Tag {n}: Stopp '{s}' gibt es nicht unter 'orte'")
    h = t.get("hotel")
    if h is not None and not (0 <= h < len(hotels)):
        fehler.append(f"Tag {n}: hotel {h} existiert nicht (0 bis {len(hotels) - 1})")
    for f in ("titel", "wochentag", "plan"):
        if not t.get(f):
            fehler.append(f"Tag {n}: Feld '{f}' fehlt oder ist leer")

for i, h in enumerate(hotels):
    if h.get("ort") not in orte:
        fehler.append(f"Hotel {i} ({h.get('stadt')}): ort '{h.get('ort')}' gibt es nicht")
    ops = h.get("optionen", [])
    if sum(1 for o in ops if o.get("tipp")) > 1:
        fehler.append(f"Hotel {i} ({h.get('stadt')}): mehr als eine Option mit tipp")
    for j, o in enumerate(ops):
        if not str(o.get("url", "")).startswith("https://"):
            fehler.append(f"Hotel {i} ({h.get('stadt')}), Option {j}: url fehlt oder ist kein https-Link")
        if not isinstance(o.get("preis"), (int, float)) or o["preis"] <= 0:
            fehler.append(f"Hotel {i} ({h.get('stadt')}), Option {j}: preis muss eine Zahl über 0 sein")
        if o.get("bewertung") is not None and not 0 <= o["bewertung"] <= 10:
            fehler.append(f"Hotel {i} ({h.get('stadt')}), Option {j}: bewertung muss zwischen 0 und 10 liegen")
        if not isinstance(o.get("extras", []), list):
            fehler.append(f"Hotel {i} ({h.get('stadt')}), Option {j}: extras muss eine Liste sein")
        R = T.get("reise", {})
        if R.get("hotelMaxProNacht") and isinstance(o.get("preis"), (int, float)) and o["preis"] > R["hotelMaxProNacht"]:
            fehler.append(f"Hotel {i} ({h.get('stadt')}), {o.get('name')}: ¥{o['preis']} pro Nacht liegt über dem Rahmen von ¥{R['hotelMaxProNacht']}")
        if R.get("hotelMinBewertung") is not None and not (o.get("bewertung") or 0) > R["hotelMinBewertung"]:
            fehler.append(f"Hotel {i} ({h.get('stadt')}), {o.get('name')}: Bewertung {o.get('bewertung')} ist nicht über {R['hotelMinBewertung']}")
        if R.get("hotelMinAnzahlBewertungen") and (o.get("bewertungen") or 0) < R["hotelMinAnzahlBewertungen"]:
            fehler.append(f"Hotel {i} ({h.get('stadt')}), {o.get('name')}: nur {o.get('bewertungen') or 0} Bewertungen (mindestens {R['hotelMinAnzahlBewertungen']})")
    n = sum(1 for t in tage if t.get("hotel") == i)
    if n != h.get("anzahlNaechte"):
        warn.append(f"Hotel {i} ({h.get('stadt')}): anzahlNaechte={h.get('anzahlNaechte')}, aber {n} Tage verweisen darauf")
    if h.get("preisMin", 0) > h.get("preisMax", 0):
        fehler.append(f"Hotel {i}: preisMin größer als preisMax")

paare = {(t.get("tag"), a, b) for t in tage for a, b in zip(t.get("stopps", []), t.get("stopps", [])[1:])}
for v in T.get("verbindungen", []):
    k = (v.get("tag"), v.get("von"), v.get("nach"))
    if v.get("art") and v["art"] not in ARTEN:
        fehler.append(f"Verbindung {k}: art '{v['art']}' unbekannt")
    if k not in paare:
        fehler.append(f"Verbindung {k}: passt zu keinem Stopp-Paar in 'tage'")
fehlt = paare - {(v.get("tag"), v.get("von"), v.get("nach")) for v in T.get("verbindungen", [])}
for k in sorted(fehlt):
    warn.append(f"Tag {k[0]}: Strecke {k[1]} → {k[2]} hat keinen Eintrag in 'verbindungen' (Linie nicht anklickbar)")

ids = set()
for p in T.get("kosten", {}).get("posten", []):
    pid = p.get("id")
    if pid in ids:
        fehler.append(f"Kosten: id '{pid}' doppelt")
    ids.add(pid)
    if p.get("einheit") not in ("person", "gesamt"):
        fehler.append(f"Kosten {pid}: einheit muss 'person' oder 'gesamt' sein")
    if p.get("waehrung") not in ("JPY", "EUR"):
        fehler.append(f"Kosten {pid}: waehrung muss 'JPY' oder 'EUR' sein")
    lo, hi, ist = p.get("schaetzungMin"), p.get("schaetzungMax"), p.get("ist")
    if (lo is None) != (hi is None):
        fehler.append(f"Kosten {pid}: schaetzungMin und schaetzungMax entweder beide setzen oder beide null")
    elif lo is not None and lo > hi:
        fehler.append(f"Kosten {pid}: schaetzungMin größer als schaetzungMax")
    if ist is not None and not isinstance(ist, (int, float)):
        fehler.append(f"Kosten {pid}: ist muss eine Zahl oder null sein")
    if ist is not None:
        if p.get("istWaehrung", p.get("waehrung")) not in ("JPY", "EUR"):
            fehler.append(f"Kosten {pid}: istWaehrung muss 'JPY' oder 'EUR' sein")
        k = p.get("istKurs")
        if k is None:
            warn.append(f"Kosten {pid}: istKurs fehlt, es wird der aktuelle Kurs genommen")
        elif not (50 < k < 400):
            fehler.append(f"Kosten {pid}: istKurs {k} ist kein plausibler Euro-Yen-Kurs")
    if lo is None and ist is None:
        warn.append(f"Kosten {pid}: weder Schätzung noch Ist-Betrag")

# Ortskürzel, die fest in der Seite stehen (z. B. für die Übersichtskarte), müssen in orte vorkommen.
seite = path.parent / "japan" / "index.html"
if seite.exists():
    import re
    for k in sorted(set(re.findall(r'"([A-Z]{3})"', seite.read_text(encoding="utf-8"))) - {"EUR", "JPY"}):
        if k not in orte:
            fehler.append(f"japan/index.html nennt den Ort '{k}', den es in orte nicht gibt")

for w in warn:
    print("Hinweis:", w)
for f in fehler:
    print("FEHLER: ", f)
print(f"\n{len(orte)} Orte, {len(tage)} Tage, {len(hotels)} Hotels geprüft: "
      f"{len(fehler)} Fehler, {len(warn)} Hinweise.")
sys.exit(1 if fehler else 0)
