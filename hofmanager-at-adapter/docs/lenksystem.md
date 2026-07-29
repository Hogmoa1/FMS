# Lenksystemexport

> **Stand: Code fertig, aber in dieser Umgebung nicht ausführbar.** Die BEV-Gitterdatei
> fehlt und ist hier nicht zu beschaffen — siehe „Was noch fehlt". Der Export verweigert
> in diesem Zustand den Dienst, statt still ungenau zu werden. Das ist beabsichtigt.

## Warum das nicht einfach eine Umrechnung ist

Der eAMA-Export liefert Koordinaten in `EPSG:31287`. Ein Lenksystem braucht
geographische Koordinaten. Zwischen beiden liegt der Wechsel des geodätischen Datums von
MGI nach ETRS89 — und dafür gibt es zwei Wege mit sehr unterschiedlichem Ergebnis:

| Weg | Was PROJ meldet | Für ein Lenksystem |
|---|---|---|
| Helmert / 7 Parameter | „MGI to ETRS89 (1)", Genauigkeit 1,5 m | **nicht zulässig** (PLAN.md §5) |
| NTv2-Gitter des BEV (GIS-Grid 2021) | „MGI to ETRS89 (8)" | der vorgeschriebene Weg |

Der Unterschied liegt in der Größenordnung, in der sich eine Fahrspur sichtbar
verschiebt. Er fällt niemandem auf, der die Zahlen ansieht — beide Wege liefern
plausible Koordinaten an plausibler Stelle.

## Die Falle, und wie sie geschlossen ist

**PROJ transformiert auch ohne Gitter.** Fehlt die Datei, wählt es stillschweigend den
Helmert-Weg und gibt allenfalls eine Warnung aus, die in einem Skriptlauf untergeht.

Der Adapter prüft deshalb zweimal:

1. Kennt PROJ einen Weg, den es mangels Gitterdatei nicht gehen kann? → Abbruch.
2. **Benutzt der gewählte Weg selbst ein vorhandenes Gitter?** → sonst Abbruch.

Die zweite Prüfung ist nicht redundant, und das ist der unangenehmste Befund dieses
Meilensteins: Für das Ziel `EPSG:4326` (WGS 84) meldet PROJ **kein** fehlendes Gitter.
Es bietet direkt „MGI to WGS 84 (3)" an, einen Helmert-Weg, und eine Prüfung, die nur
nach fehlenden Gittern schaut, hätte diesen Export klaglos durchgelassen. Wer den
Adapter fortführt, sollte diese Prüfung nicht wegoptimieren.

Zusätzlich läuft jede Transformation mit `allow_ballpark=False`.

## Ausgabe

GeoJSON-`FeatureCollection`, Zielsystem `EPSG:4258` (ETRS89, geographisch). Je Feature
die Ebene (`feldstueck` oder `schlag`), Betriebsnummer, Nummern, Nutzungsart und Fläche.

Der Export trägt seinen eigenen Transformationsweg mit:

```json
"hofmanager_at_adapter": {
  "zweck": "Lenksystem",
  "transformation": {
    "quell_crs": "…", "ziel_crs": "…",
    "operation": "… MGI to ETRS89 (8) …",
    "genauigkeit_m": 0.05,
    "gitter": ["at_bev_AT_GIS_GRID_2021_09_28.tif"]
  },
  "hinweis": "Erinnerungs- und Arbeitshilfe, keine Vermessungsleistung. …"
}
```

Wer den Export später prüft, soll nicht rekonstruieren müssen, wie die Koordinaten
entstanden sind.

## Was noch fehlt

**Die Gitterdatei.** PROJ erwartet `at_bev_AT_GIS_GRID_2021_09_28.tif`. Sie ist in dieser
Entwicklungsumgebung nicht zu beschaffen: Der Egress-Proxy lehnt sowohl `cdn.proj.org`
als auch `bev.gv.at` mit `403` ab. Auf einem Rechner mit freiem Netzzugang genügt:

```bash
projsync --file at_bev_AT_GIS_GRID_2021_09_28.tif
```

Alternativ die Datei direkt vom BEV beziehen (GIS-Grid 2021, Quelle `Q-BEV-GISGRID-2021`)
und in das PROJ-Datenverzeichnis legen. Danach läuft der Export ohne Codeänderung.

Solange sie fehlt, ist der Transformationspfad **nicht erprobt**. Der Schutzmechanismus
ist getestet, die Transformation selbst nicht — diese Unterscheidung gehört in jede
Aussage über den Stand.

## Offene Fragen, die nicht geraten werden

1. **ETRS89 oder WGS 84?** Der Adapter liefert ETRS89 (`EPSG:4258`), weil PLAN.md §5 das
   so vorgibt. GNSS-Empfänger arbeiten in WGS 84. Die beiden Systeme laufen durch die
   Kontinentaldrift auseinander; welchen Bezug ein konkretes Terminal erwartet, ist eine
   Frage an den Hersteller, keine an den Adapter.
2. **Welches Format erwartet das Terminal?** GeoJSON ist die neutrale Zwischenstufe.
   ISOXML (TASKDATA), Shapefile oder KML sind gängig, unterscheiden sich je Hersteller
   und werden hier nicht auf Verdacht gebaut.
3. **Feldstücks- oder Schlaggrenze?** Der Export liefert beide Ebenen; welche für die
   Fahrspur maßgeblich ist, entscheidet der Betrieb. `nur_feldstuecke=True` liefert nur
   die Außengrenzen.
4. **Höhen.** Der Export ist zweidimensional. Für Höhen führt das BEV ein eigenes
   Höhen-Grid; ob ein Lenksystem sie braucht, ist offen.

## Abgrenzung

Der Export ist eine **Arbeitshilfe, keine Vermessungsleistung**. Die Geometrien stammen
aus dem MFA-Antrag, nicht aus einer Grenzvermessung; sie geben die Antragsflächen wieder,
nicht den Grenzverlauf im Sinne des Katasters. Vor dem Einsatz am Terminal gehört der
Export gegen eine bekannte Referenz geprüft.
