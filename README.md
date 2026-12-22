# Japan-Trip mit den Boys · 8.–25. März 2027

Interaktive Reiseübersicht: Karte mit Zeitstrahl, Tagespläne, Orts-Highlights (Kultur, Essen, Trinken) mit Google-Maps-Links, Transport, Hotels, Onsen mit Tattoos, Budget-Rechner und Checkliste.

## Aufbau

| Datei | Inhalt |
|---|---|
| `trip.json` | **Alle Reisedaten.** Hier wird geändert. |
| `index.html` | Übersichtsseite mit den drei Karten. Wird mit Mini-Karten aus den Routen erzeugt, Texte direkt in der Datei. |
| `japan/index.html` | Japan-Seite: liest `../trip.json` und zeigt Karte, Zeitstrahl und Tabellen. Muss bei Routenänderungen nicht angefasst werden. |
| `tools/check.py` | Prüft `trip.json` auf Tippfehler und kaputte Verweise. |
| `griechenland/index.html` | Roadtrip Griechenland: Karte mit Tagesansicht, kleineren Zielen und Abstechern pro Tag, Kosten. Eine Datei, Fotos sind eingebettet. Direkt zu einem Tag mit `#tag-5`. |
| `tuerkei/index.html` | Roadtrip Türkei, gleich aufgebaut. Verworfen (Dezember 2026, Entscheidung für Griechenland), bleibt als Archiv online und steht auf der Startseite nur noch klein unten. |

Es gibt keinen Build-Schritt. Karte: Leaflet mit Kacheln von Esri und OpenStreetMap.

## Drei Karten, eine Adresse

| Adresse | Karte |
|---|---|
| `/` | Übersicht mit allen drei Karten |
| `/japan/` (oder `/jp`) | Japan-Trip |
| `/griechenland/` (oder `/gr`) | Roadtrip Griechenland |
| `/tuerkei/` (oder `/tr`) | Roadtrip Türkei (verworfen, Archiv) |

Jede Karte hat oben einen Link „← Alle Karten“ zurück zur Übersicht. Alte Links wie `/#tag-12` leitet die Übersicht auf `/japan/#tag-12` weiter. Die Kurzadressen stehen in `netlify.toml`. Die beiden Roadtrip-Seiten brauchen kein `trip.json`, man kann sie auch lokal per Doppelklick öffnen.

## Daten ändern

1. `trip.json` bearbeiten (direkt auf GitHub mit dem Stift-Symbol oder lokal).
2. Prüfen: `python3 tools/check.py`
3. Committen und pushen, Netlify oder Cloudflare veröffentlicht automatisch.

### Die wichtigsten Bereiche in `trip.json`

**`orte`**: jeder Ort mit Kürzel als Schlüssel, z. B. `"BEP"` für Beppu.

```json
"BEP": {
  "jp": "別府", "name": "Beppu", "lat": 33.28, "lon": 131.49,
  "label": "r",
  "kultur":  [{ "text": "Takegawara Onsen, Badehaus von 1938", "maps": "Takegawara Onsen" }],
  "essen":   [{ "text": "Toriten, Oitas Hähnchen-Tempura", "maps": "Toyotsune Beppu" }],
  "trinken": [{ "text": "Izakaya um Kitahama", "maps": "Kitahama Beppu" }]
}
```

- `label`: Seite der Beschriftung auf der Karte, `l` links, `r` rechts, `t` oben, `b` unten.
- `maps`: Suchbegriff für den Google-Maps-Knopf, am besten der englische Name.
- `klein: true`: Ort wird auf dem Handy in der Gesamtansicht nicht beschriftet.
- Koordinaten: in Google Maps rechtsklicken, die erste Zahl ist `lat`, die zweite `lon`.

**`tage`**: ein Eintrag pro Reisetag, in Reihenfolge.

```json
{
  "tag": 14, "wochentag": "So", "region": "Yamaguchi",
  "titel": "Kanmon-Straße, Fischmarkt und Torii an der Klippe",
  "art": "car",
  "stopps": ["FUK", "KAN", "MOT", "NAG"],
  "tags": ["Auto ~185 km"],
  "plan": ["Erster Punkt", "Zweiter Punkt"],
  "essen": "…", "abseits": "…",
  "uebernachtung": "Nagato Yumoto, 1 Nacht",
  "hotel": 6
}
```

- `art`: `car` Mietwagen, `tr` Zug/Fähre, `sk` Shinkansen, `fl` Flug, `loc` vor Ort, `arr` Ankunft, `dep` Abreise. Bestimmt Linie und Farbe.
- `stopps`: Ort-Kürzel aus `orte`, in Fahrtreihenfolge. Daraus wird die Linie auf der Karte.
- `tags`: Chips im Tag. Ein Tag mit „Auto “ wird rot, „Autofrei“ rosa.
- `hotel`: Nummer des Hotels in `hotels` (gezählt ab 0), `null` ohne Übernachtung.

**`verbindungen`**: Infos zu jeder Strecke zwischen zwei Stopps eines Tages. Erscheinen beim Klick auf die Linie in der Karte und in der Tagesansicht.

```json
{ "tag": 14, "von": "FUK", "nach": "KAN", "mittel": "Mietwagen, Kyushu-Autobahn",
  "dauer": "ca. 1:30 h", "strecke": "ca. 90 km", "preis": "Maut über ETC", "hinweis": "…" }
```

`tag`, `von` und `nach` müssen zu zwei aufeinanderfolgenden `stopps` des Tages passen. Optional `art` setzt die Linie für diese eine Strecke, wenn sie anders ist als der Tag (am 9.3. ist der Tag ein Flug, die Fahrten danach haben `"art": "car"`). Ändert ihr die Stopps eines Tages, meldet `tools/check.py` fehlende oder überflüssige Verbindungen.

**`hotels`**: erscheinen im Abschnitt „Hotels“, im Tagesplan, als ToDo in der Checkliste „Vor der Reise erledigen“ und als Kostenposten. `ort` (Kürzel), `naechte`, `stadt`, `empfehlung`, `alternativen`, `preis` (Text), `hinweis`, `preisMin`/`preisMax` in Yen pro Nacht für das Zimmer, `anzahlNaechte`, `optionen`.

`optionen` sind bis zu vier Unterkünfte pro Übernachtung (Booking.com-Suche vom 22.12.2026, 3 Erwachsene, 1 Zimmer):

```json
{
  "name": "Lodge Toranoyu", "preis": 16800, "preisGesamt": 16800,
  "bewertung": 7.7, "bewertungen": 112, "typ": "Ryokan",
  "lage": "Kokonoe, ca. 20 Min. von Kurokawa", "extras": ["Onsen", "Parken gratis"],
  "url": "https://www.booking.com/hotel/jp/…", "tipp": true
}
```

Der Rahmen steht in `reise`: `hotelMaxProNacht` (17000), `hotelMinBewertung` (6, die Bewertung muss darüber liegen) und `hotelMinAnzahlBewertungen` (20). `tools/check.py` meldet jede Option, die den Rahmen verletzt.

- `preis`: Yen pro Nacht für das Zimmer, `preisGesamt`: alle Nächte zusammen. Pro Person rechnet die Seite mit `reise.personen`.
- `bewertung`: Note von 0 bis 10 laut Booking.com.
- `tipp`: höchstens eine Option pro Hotel, sie steht dann auch in `empfehlung`.

**`kosten.posten`**: jeder Kostenpunkt mit Schätzung und echtem Betrag.

```json
{
  "id": "hotel-bep", "kategorie": "Hotels",
  "posten": "Beppu, 10.–11.3. (2 Nächte)",
  "einheit": "gesamt", "waehrung": "JPY",
  "schaetzungMin": 60000, "schaetzungMax": 140000,
  "ist": null, "notiz": "Ein Zimmer für alle"
}
```

- `einheit`: `person` = jeder zahlt das (Flug, Essen), `gesamt` = einmal für die Gruppe (Zimmer, Auto). Die Seite teilt `gesamt` durch die Personenzahl.
- `waehrung`: `JPY` oder `EUR`, gilt für Schätzung und `ist`.
- `ist`: tatsächlich bezahlter Betrag, `null` solange offen. Die Prognose nimmt `ist`, sonst die Mitte der Schätzung.
- `istWaehrung`: `EUR` oder `JPY`, in welcher Währung bezahlt wurde (fehlt es, gilt `waehrung`).
- `istKurs`: Euro-Yen-Kurs am Tag der Eintragung, z. B. `172.5`. Damit wird der bezahlte Betrag umgerechnet, auch wenn sich der Kurs später ändert.
- `istDatum`: Tag der Eintragung, `JJJJ-MM-TT`.

Die Seite holt beim Öffnen den Tageskurs der EZB (über frankfurter.dev). Er gilt für alle Schätzungen und für neue Einträge. Klappt der Abruf nicht, gilt `reise.wechselkurs`.
- Neue Posten einfach anhängen, Posten mit gleicher `kategorie` werden gruppiert.

Auf der Seite kann man Ist-Beträge auch direkt eintragen, Betrag eintragen und € oder ¥ wählen; Kurs und Datum werden automatisch mitgespeichert. Die bleiben nur im eigenen Browser. Damit alle sie sehen: „Als JSON kopieren“, den Block `posten` in `trip.json` ersetzen, prüfen, pushen.

**Weitere Bereiche:** ``checkliste`, `quellen`, `reise` (Startwerte für Personenzahl und Wechselkurs).

### Beispiel: Ort einfügen
Einen Abstecher nach Kobe am 18. März: unter `orte` einen Eintrag `"KOB"` mit Koordinaten anlegen und am Tag 18 die Stopps auf `["KUR", "HIM", "KOB", "OSA"]` ändern. Mehr braucht es nicht.

## Lokal ansehen

Weil die Seite `trip.json` nachlädt, funktioniert ein Doppelklick auf `japan/index.html` nicht, der Browser blockiert das. Stattdessen im Repo-Ordner:

```bash
python3 -m http.server 8000
```

und dann http://localhost:8000 öffnen (Japan direkt unter http://localhost:8000/japan/).

## Online stellen (Repo bleibt privat)

### Variante A: Netlify (am schnellsten)
1. Auf https://app.netlify.com anmelden (mit GitHub).
2. **Add new site → Import an existing project → GitHub** → `jakobemil/JapanTripMitDenBoys` wählen.
3. Build command leer lassen, Publish directory `.` (steht schon in `netlify.toml`).
4. **Deploy**. Unter *Site configuration → Change site name* einen Namen vergeben, z. B. `japan-boys-2027` → `https://japan-boys-2027.netlify.app`.

Die Seite ist für jeden mit Link erreichbar. Ein Passwortschutz kostet bei Netlify extra.

### Variante B: Cloudflare Pages mit Zugangsschutz (nur eingeladene Leute)
1. Auf https://dash.cloudflare.com → **Workers & Pages → Create → Pages → Connect to Git** → Repo wählen.
2. Framework preset: *None*, Build command leer, Build output directory `/`.
3. **Save and Deploy** → Adresse `https://<name>.pages.dev`.
4. Zugriff beschränken: im Pages-Projekt unter **Settings → Access policy** (bzw. Zero Trust → Access → Applications) eine Policy anlegen, „Emails“ mit den Adressen der Mitreisenden. Wer die Seite öffnet, bekommt dann einen Code per E-Mail. Kostenlos bis 50 Nutzer.

### Variante C: GitHub Pages
Nur mit öffentlichem Repo (GitHub Free) oder GitHub Pro. Settings → Pages → Branch `main`, Ordner `/ (root)`.

## Suchmaschinen

`robots.txt`, `_headers`, `netlify.toml` und ein Meta-Tag sagen Suchmaschinen, dass sie die Seite nicht indexieren sollen. Das ist kein Schutz, aber die Seite taucht so nicht bei Google auf.

## Änderungen

`trip.json` bearbeiten und pushen. Netlify und Cloudflare veröffentlichen jeden Push auf `main` automatisch neu.
