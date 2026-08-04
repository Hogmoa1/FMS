# Lenksystemexport

> **Stand: Code fertig, Transformationspfad in dieser Umgebung nicht ausführbar.** Die
> BEV-Gitterdatei fehlt und ist hier nicht zu beschaffen. Der Export verweigert in diesem
> Zustand den Dienst, statt still ungenau zu werden. Das ist beabsichtigt.

## Der Weg: MGI → ETRS89 → WGS 84

Der eAMA-Export liefert `EPSG:31287`. Das Terminal arbeitet in WGS 84. Dazwischen liegt
ein Datumswechsel — und der Adapter geht ihn **immer über ETRS89**, nie direkt:

| Schritt | Von → Nach | Was passiert | Gitter | Genauigkeit laut PROJ |
|---|---|---|---|---|
| 1 | `EPSG:31287` → `EPSG:4258` | der eigentliche Datumsübergang MGI → ETRS89 | **Pflicht** (BEV NTv2, GIS-Grid 2021) | Gitterweg, cm-Bereich |
| 2 | `EPSG:4258` → `EPSG:4326` | `ETRS89 to WGS 84 (1)` — erklärte Gleichwertigkeit | keines | 1,0 m |

Schritt 2 verschiebt die Koordinaten nachweislich nicht: `(13,0 | 47,5)` geht unverändert
durch. Es ist ein Etikettenwechsel, keine Rechnung.

## Warum nicht direkt nach WGS 84

Weil PROJ für `EPSG:31287` → `EPSG:4326` einen **Helmert-Weg anbietet und dabei kein
fehlendes Gitter meldet**:

```
axis order change (2D) + Inverse of Austria Lambert + MGI to WGS 84 (3) + axis order change (2D)
```

Wer direkt transformiert, bekommt klaglos Zahlen, die um den systematischen MGI-Verzug
danebenliegen — und nichts an der Ausgabe verrät es. Eine Prüfung, die nur nach
*fehlenden* Gittern schaut, hätte diesen Export durchgewinkt. Genau deshalb ist die
Zwischenstation ETRS89 erzwungen und nicht bloß empfohlen: Sie ist die Stelle, an der
sich der Gitterzwang überhaupt durchsetzen lässt.

Wer den Adapter fortführt: `baue_kette()` darf nie eine direkte Verbindung Quelle → Ziel
bauen, auch wenn das kürzer aussieht.

## Zur Genauigkeit, ohne Schönfärberei

Schritt 2 trägt eine Unsicherheit von 1,0 m und **dominiert damit die Kette**. Es wäre
unredlich, den Gitterschritt als Genauigkeitsgewinn zu verkaufen und diese Zahl zu
verschweigen — der Export weist deshalb den begrenzenden Schritt ausdrücklich aus.

Das entwertet Schritt 1 aber nicht, und der Unterschied ist der entscheidende:

- **Schritt 1** beseitigt eine *systematische, örtlich variierende* Verzerrung. Ohne ihn
  ist jedes Feldstück anders falsch — die Kontur selbst verzieht sich.
- **Schritt 2** erklärt zwei Realisierungen für gleichwertig. Die verbleibende
  Unsicherheit ist ein *gleichmäßiger* Datumsoffset über den ganzen Betrieb.

Für eine Fahrspur sind das zwei sehr verschiedene Fehler. Ein gleichmäßiger Versatz
verschiebt alle Spuren gemeinsam; ein Helmert-Restklaffen verbiegt die Feldgrenze
gegenüber der Nachbarfläche.

Ob der Betrieb den 1-m-Offset praktisch spürt, hängt daran, in welchem Bezugsrahmen sein
Korrekturdienst arbeitet. Das ist eine Frage an den RTK-Anbieter und wird hier nicht
beantwortet.

## Die Schutzmechanismen

1. Meldet PROJ für **Schritt 1** ein fehlendes Gitter → Abbruch mit Namen und Bezugsquelle.
2. Benutzt der gewählte Weg in **Schritt 1** kein vorhandenes Gitter → Abbruch.
3. `allow_ballpark=False` in jedem Schritt schließt Näherungswege aus.
4. Gemischte Quell-CRS im Export → Abbruch statt stillschweigender Vereinheitlichung.

Für Schritt 2 gilt kein Gitterzwang — dort gibt es kein Gitter, und es wäre eine
Scheinprüfung.

## Ausgabe

GeoJSON-`FeatureCollection` in `EPSG:4326`. Je Feature die Ebene (`feldstueck` oder
`schlag`), Betriebsnummer, Nummern, Nutzungsart und Fläche. Der Export trägt seinen
Weg mit:

```json
"hofmanager_at_adapter": {
  "zweck": "Lenksystem",
  "transformation": {
    "quell_crs": "EPSG:31287",
    "ziel_crs": "EPSG:4326",
    "schritte": [
      {"von": "EPSG:31287", "nach": "EPSG:4258",
       "operation": "… MGI to ETRS89 (8) …",
       "gitter": ["at_bev_AT_GIS_GRID_2021_09_28.tif"]},
      {"von": "EPSG:4258", "nach": "EPSG:4326",
       "operation": "… ETRS89 to WGS 84 (1) …",
       "genauigkeit_m": 1.0, "gitter": []}
    ],
    "genauigkeit_begrenzt_durch": {
      "schritt": "EPSG:4258 → EPSG:4326", "genauigkeit_m": 1.0
    }
  },
  "hinweis": "Erinnerungs- und Arbeitshilfe, keine Vermessungsleistung. …"
}
```

Wer den Export später prüft, soll nicht rekonstruieren müssen, wie die Koordinaten
entstanden sind — und soll sehen, was die Genauigkeit begrenzt.

## Was noch fehlt

**Die Gitterdatei.** PROJ erwartet `at_bev_AT_GIS_GRID_2021_09_28.tif`. In dieser
Entwicklungsumgebung nicht zu beschaffen: Der Egress-Proxy lehnt `cdn.proj.org` und
`bev.gv.at` mit `403` ab. Auf einem Rechner mit freiem Netzzugang genügt:

```bash
projsync --file at_bev_AT_GIS_GRID_2021_09_28.tif
```

Alternativ direkt vom BEV beziehen (GIS-Grid 2021, Quelle `Q-BEV-GISGRID-2021`) und in das
PROJ-Datenverzeichnis legen. Danach läuft der Export ohne Codeänderung.

Solange sie fehlt, ist **Schritt 1 nicht erprobt**. Getestet sind: der Schutzmechanismus,
der Kettenaufbau, und Schritt 2 vollständig — er ist der einzige Teil, der ohne die
BEV-Datei läuft. Diese Unterscheidung gehört in jede Aussage über den Stand.

## Offene Fragen, die nicht geraten werden

1. **Welches Format erwartet das Terminal?** GeoJSON ist die neutrale Zwischenstufe.
   ISOXML (TASKDATA), Shapefile und KML sind gängig, unterscheiden sich je Hersteller und
   werden nicht auf Verdacht gebaut.
2. **In welchem Bezugsrahmen arbeitet der Korrekturdienst?** Davon hängt ab, ob der
   1-m-Offset aus Schritt 2 praktisch auftritt oder rechnerisch bleibt.
3. **Feldstücks- oder Schlaggrenze?** Der Export liefert beide Ebenen;
   `nur_feldstuecke=True` liefert nur die Außengrenzen.
4. **Höhen.** Der Export ist zweidimensional. Das BEV führt dafür ein eigenes Höhen-Grid;
   ob ein Lenksystem es braucht, ist offen.

## Abgrenzung

Der Export ist eine **Arbeitshilfe, keine Vermessungsleistung**. Die Geometrien stammen
aus dem MFA-Antrag, nicht aus einer Grenzvermessung; sie geben Antragsflächen wieder,
nicht den Grenzverlauf im Sinne des Katasters. Vor dem Einsatz am Terminal gehört der
Export gegen eine bekannte Referenz geprüft.
