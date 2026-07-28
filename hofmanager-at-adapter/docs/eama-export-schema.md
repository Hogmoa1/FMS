# Struktur des eAMA-Flächenexports (Feldstücksliste)

> **Herkunft und Reichweite dieser Beschreibung.** Sie ist an **einem** realen Export
> abgelesen (Förderart `MFA2026`, Exportzeitstempel 2026-07-06) und beschreibt genau das,
> was in dieser Datei vorkam. Sie ist **keine** Schemadokumentation der AMA. Eine
> veröffentlichte XSD wurde nicht gefunden — solange das so ist, gilt jede Aussage hier
> als Beobachtung, nicht als Zusicherung.
>
> **Der Referenzexport liegt nicht im Repository** und wird dort auch nicht abgelegt: Er
> enthält echte Betriebsdaten (PLAN.md §5). Die Fixtures in `fixtures/` bilden nur die
> *Form* nach; alle Werte darin sind erfunden.
>
> Register-ID: `Q-REF-EAMA-2026` in `docs/quellen.md`.

## Rahmen

| Eigenschaft | Beobachtung |
|---|---|
| Kodierung | `ISO-8859-1`, in der XML-Deklaration angegeben. Umlaute in Nutzungsartbezeichnungen (`GLÖZ HECKE / UFERGEHÖLZ`) zerfallen, wenn die Datei als UTF-8 gelesen wird. |
| Wurzelelement | `<feldstuecksliste>` mit Attribut `datum` (ISO-Zeitstempel) |
| Namensraum | `http://feldstuecksliste.gsc.services.ama.at/2016/` — die Jahreszahl bezeichnet die **Schemaversion**, nicht das Antragsjahr: Der MFA-2026-Export trug unverändert `2016`. |
| Geometrie-Namensraum | `http://www.opengis.net/gml` |
| Umfang der Referenz | 18 Feldstücke, 129 Schläge, rund 100 ha, 340 kB |

Der Parser erkennt Elemente an ihrem **lokalen Namen** und ignoriert den Namensraum.
Wird die Schemaversion in einem künftigen Antragsjahr angehoben, läuft der Import weiter
und meldet die Abweichung, statt mit „kein Feldstück gefunden" abzubrechen.

## Elemente

### Wurzel `<feldstuecksliste>`

| Element | Anzahl | Beobachteter Wert |
|---|---|---|
| `hauptbetriebsnummer` | 1 | siebenstellig |
| `bbknummer` | 1 | vierstellig — Bedeutung `UNBELEGT` |
| `foerderart` | 1 | `MFA2026` |
| `feldstuecke` | 1 | Container |

### `<feldstueck>`

Attribut `lfdnr`. Elementreihenfolge im Referenzexport durchgängig stabil:
`nummer, betriebsnummer, bezeichnung, nutzungsart, flaeche, geometrie, schlaege`.

| Element | Anzahl | Anmerkung |
|---|---|---|
| `nummer` | 1 | **nicht** betriebsweit eindeutig — siehe unten |
| `betriebsnummer` | 1 | **kann von der Hauptbetriebsnummer abweichen** |
| `bezeichnung` | 1 | Freitext des Betriebs („HAUSACKER") |
| `nutzungsart/code` | 1 | Buchstabencodes: `A`, `G`, `L`, `S` |
| `nutzungsart/bezeichnung` | 1 | `ACKERLAND`, `GRÜNLAND`, `ALMEN`, `SPEZIALKULTUREN` |
| `flaeche` | 1 | Hektar, vier Nachkommastellen, Punkt als Dezimaltrenner |
| `geometrie` | 1 | `gml:Polygon`, `exterior` und optional mehrere `interior` |
| `schlaege` | 1 | Container |

### `<schlag>`

Attribut `lfdnr`. Optionale Elemente entfallen ersatzlos; beobachtete Reihenfolgen:

| Häufigkeit | Elementfolge |
|---|---|
| 99× | `nummer, nutzungsart, flaeche_brutto, flaeche_netto, ln_anteil, kz_laerchenwiese_jn, flaeche_beschirmung, kz_keine_beschirmung_jn, geometrie` |
| 12× | `nummer, nutzungsart, flaeche_brutto, flaeche_netto, codes, geometrie` |
| 8× | `nummer, nutzungsart, flaeche_brutto, flaeche_netto, codes, begruenungsvariante, geometrie` |
| 7× | `nummer, nutzungsart, flaeche_brutto, flaeche_netto, geometrie` |
| 2× | `nummer, nutzungsart, geometrie` |
| 1× | `nummer, nutzungsart, flaeche_brutto, flaeche_netto, begruenungsvariante, geometrie` |

| Element | Optional | Anmerkung |
|---|---|---|
| `nummer` | nein | eindeutig **innerhalb** des Feldstücks |
| `nutzungsart/code` | nein | dreistellige Zahlencodes — **eigene Codeliste**, nicht die der Feldstücke |
| `flaeche_brutto`, `flaeche_netto` | ja | fehlen bei Punktgeometrien |
| `codes` | ja | kommaseparierte Liste, beobachtet: `DIV`, `MS`, `PSMCS`. Bedeutung `UNBELEGT` |
| `begruenungsvariante` | ja | `code` + `bezeichnung`, beobachtet: `394` / `VARIANTE 2 ÖPUL`, `398` / `VARIANTE 6 ÖPUL` |
| `ln_anteil` | ja | Freitextklassen, beobachtet: neun Prozentklassen plus `Biodiversitätsfläche` |
| `kz_laerchenwiese_jn` | ja | im Referenzexport durchgängig `N` |
| `flaeche_beschirmung` | ja | Hektar |
| `kz_keine_beschirmung_jn` | ja | im Referenzexport durchgängig `N` |
| `geometrie` | nein | `gml:Polygon` **oder** `gml:Point` |

Die vier zuletzt genannten Felder traten ausschließlich an Schlägen des Almfeldstücks auf.
Der Adapter führt sie deshalb als `Almangaben` typisiert mit — durchgereicht, nicht gedeutet.

### Geometrie

* `srsName="EPSG:31287"` auf jedem Polygon und jedem Punkt, im Referenzexport einheitlich.
* `srsDimension="2"`, Koordinaten als Leerzeichen-getrennte `x y`-Folge in einer `posList`.
* Außenringe sind geschlossen (erster Punkt = letzter Punkt).
* Innenringe (`interior`) kommen auf **beiden** Ebenen vor: 8× am Feldstück, 5× am Schlag.
* 2 Schläge tragen `gml:Point` statt eines Polygons und haben **keine** Flächenangabe.

**Es wird nicht transformiert.** Der Verwendungszweck (Anzeige, Flächenberechnung,
Lenksystem, RTK) ist beim Import nicht bekannt, und PLAN.md §5 untersagt
Koordinatentransformationen ohne geklärten Zweck. Das Quell-CRS wird unverändert
mitgeführt und an den Integrationskontrakt weitergereicht.

## Drei Befunde, die den Import prägen

**1. Die Feldstücksnummer allein ist kein Schlüssel.** Im Referenzexport trägt sowohl ein
Feldstück des Hauptbetriebs als auch eines der Alm die Nummer `2`. Unterschieden werden
sie nur durch `betriebsnummer`. Ein Import, der auf die Nummer allein schlüsselt,
überschreibt hier stillschweigend ein Feldstück. Der Adapter schlüsselt deshalb auf das
Paar `(betriebsnummer, nummer)`.

**2. Ein Export kann mehrere Betriebsnummern enthalten.** Die Alm erscheint mit eigener
siebenstelliger Nummer in der Feldstücksliste des Hauptbetriebs. „Ein Betrieb = eine
Betriebsnummer" trägt als Annahme nicht.

**3. Die Flächen stimmen nicht überall überein.** Im Referenzexport wich die Summe der
Schlag-Bruttoflächen bei zwei Feldstücken von der Feldstücksfläche ab: einmal um +1,59 %,
einmal um +9,94 %. Beim Almfeldstück lag die Nettosumme rund 21,8 ha unter der
Bruttosumme. Solche Abweichungen werden **gelistet, nicht geglättet** — sie sind das
Signal, nicht das Rauschen.

## Was ausdrücklich `UNBELEGT` ist

Die folgenden Punkte lassen sich aus dem Export **nicht** erschließen und werden deshalb
weder im Modell noch in der Oberfläche gedeutet:

1. Bedeutung der Schlagcodes `DIV`, `MS`, `PSMCS`.
2. Bedeutung und Verwendung der `bbknummer`.
3. Förderrechtliche Wirkung von `ln_anteil`, `kz_laerchenwiese_jn` und
   `flaeche_beschirmung` — insbesondere, wie sie in die anrechenbare Futterfläche eingehen.
4. Ob die Differenz `flaeche_brutto − flaeche_netto` stets aus der Beschirmung stammt.
5. Welche Abweichung zwischen Feldstücks- und Schlagflächensumme förderrechtlich zulässig
   ist. Die Schwellen in der Prüfung sind technische Voreinstellungen, keine Grenzwerte.
6. Ob die Codelisten über Antragsjahre stabil sind.

Diese sechs Punkte gehören in die Quellenrecherche zu M3 — nicht in eine Annahme.

## Grenzen dieser Beschreibung

Ein einziger Export eines einzigen Betriebs eines einzigen Antragsjahrs. Nicht
beobachtet und daher offen: Betriebe ohne Alm, Betriebe mit Gemeinschaftsweiden,
Weinbau- und Spezialkulturbetriebe mit anderen Codelisten, Exporte früherer Antragsjahre,
Exporte mit leerer Feldstücksliste. Vor dem ersten Pilotbetrieb sollten mindestens zwei
weitere Exporte unterschiedlicher Betriebstypen gegengelesen werden — der Aufwand dafür
steckt in der Bandbreite von PLAN.md §10.1, Zeile M1.
