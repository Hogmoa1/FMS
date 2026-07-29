# Struktur der eAMA-„Feldstücksliste mit Grundstücken"

> **Herkunft und Reichweite.** Abgelesen an **einem** realen Dokument (Förderart
> `MFA 2026`, 22 Seiten, erstellt 2026-07-29). Keine Formatdokumentation der AMA — das
> Dokument ist ein Druckerzeugnis, kein Datenformat.
>
> **Das Referenzdokument liegt nicht im Repository**: Es enthält Namen, eine echte
> Betriebsnummer und echte Grundstücksnummern (PLAN.md §5). Im Repo stehen nur diese
> Beschreibung und zwei synthetische Nachbauten.
>
> Register-ID: `Q-REF-GRUNDSTUECKE-2026` in `docs/quellen.md`.

## Warum dieses Dokument die Katasterbrücke trägt

PLAN.md M2 sieht eine geometrische Verschneidung BEV-Grundstücke × MFA-Schläge vor. Die
Feldstücksliste mit Grundstücken liefert dieselbe Zuordnung **bereits fertig** — und zwar
so, wie die AMA sie führt, inklusive Rechtsverhältnis und Teilfläche je Grundstück.

Das ersetzt die Verschneidung nicht, es ergänzt sie:

| | Zuordnung aus dem Dokument | Geometrische Verschneidung |
|---|---|---|
| beantwortet | *was gilt* | *ob es geometrisch aufgeht* |
| braucht | nur eAMA-Ausdrucke | BEV-DKM-Daten |
| Ergebnis | Grundstücksliste, Rechtsverhältnis, Teilfläche | Restflächen, Überlappungen, Grenzabweichungen |
| Stand | ✅ umgesetzt | offen, siehe unten |

## Zeilenarten

| Art | Beispiel | Bemerkung |
|---|---|---|
| Feldstückskopf | `2167832 1 HAUSACKER 7,3563 A 1 GLÖZ HECKE / UFERGEHÖLZ 0,1169` | enthält bereits den **ersten** Schlag |
| Schlag | `2 GRÜNBRACHE 0,0222 DIV` | Nummer, Nutzung, Fläche, optional Codes |
| Almschlag | `126 ALMWEIDEFLÄCHE, Brutto-Fläche 0,1726 ha; Beschirmung 0,0000 ha; Biodiversitätsfläche 0,0172` | mehrere Flächen in einer Zeile |
| Grundstück | `KG 51018, Grundstück 234/1, Rechtsverhältnis E 0,05 05` | Rechtsverhältnis ist **optional** |
| ohne Bezug | `KG ?, Grundstück ? 0,00 02` | Fläche ohne Katasterzuordnung |
| Summe | `*** SUMME ALLER SCHLÄGE *** 78,3355` | letzte Datenzeile |

## Drei Eigenheiten, die einen naiven Parser zerlegen

**1. Zeilenumbrüche erzeugen Phantomschläge.** Ein Schlageintrag kann umbrechen:

```
5 FUTTERRÜBEN (RUNKELRÜBEN, BURGUND KOHLRÜBEN), VARIANTE
6 ÖPUL 0,6477 PSMCS
```

Die zweite Zeile beginnt mit `6` und sieht aus wie Schlag 6 — der echte Schlag 6 folgt
später mit 4,9314 ha. Ein Parser ohne Gegenmaßnahme legt hier einen Schlag mit fremder
Fläche an; in einer Flächenbilanz fällt das nicht auf. Der Adapter betrachtet einen
Eintrag erst als vollständig, wenn er auf eine Fläche endet.

**2. Die Flächenangabe ist zerteilt.** Die Spaltensetzung zerlegt `0,0505` zu `0,05 05`.
Wer die Leerzeichen als Trenner liest, bekommt `0,05`.

**3. Am Seitenumbruch geht die Schlagnummer verloren.** Zweimal im Referenzdokument stand
die Nutzung ohne führende Nummer:

```
LSE BÄUME / BÜSCHE (1 Stück) ------
```

Beide Fälle entsprechen den Schlägen, die im XML-Export eine **Punktgeometrie** tragen
und dort ebenfalls keine Fläche haben — die Strichfolge steht für „keine Fläche". Die
Nummer aus der Reihenfolge zu ergänzen wäre bequem und geraten. Der Adapter setzt `?`
und lässt den Abgleich melden, dass hier von Hand zu bestätigen ist.

## Was der Abgleich gegen den XML-Export ergab

Beide Dokumente beschreiben denselben Betrieb, unabhängig erzeugt. Am Referenzmaterial:

| Größe | Wert |
|---|---|
| Schläge in beiden Dokumenten | 129 / 129, davon 127 automatisch zuordenbar |
| Grundstücksbezüge | 423 Zeilen auf 130 verschiedene Grundstücke in 4 Katastralgemeinden |
| Katastersumme gegen MFA-Bruttofläche | 100,1687 ha gegen 100,1842 ha (−0,0155 ha) |
| Schläge über 5 % Abweichung | **keiner** — größte Einzelabweichung −0,79 % |
| Fläche ohne Katasterbezug | 0,0005 ha |
| Summenzeile des PDF | 78,3355 ha — identisch mit der **Netto**-Schlagsumme des XML-Exports |

Die letzte Zeile ist der stärkste Beleg dafür, dass beide Dokumente denselben Datenstand
beschreiben: Die Summenzeile des Ausdrucks trifft die Nettosumme des XML-Exports auf vier
Nachkommastellen. Die verbleibenden Zentiar-Differenzen erklärt die Fußzeile des Dokuments
selbst: „Die Fläche wird nach der vierten Nachkommastelle abgeschnitten."

**Stand-Warnung:** Der XML-Export stammt vom 2026-07-06, die Grundstücksliste vom
2026-07-29, und sie ist als „IN BEARBEITUNG" gekennzeichnet. Abweichungen zwischen beiden
können ein Zeitversatz sein und kein Datenfehler. Der Abgleich meldet das, bevor jemand
anfängt, Flächen zu suchen.

## Was ausdrücklich `UNBELEGT` ist

1. **Die Rechtsverhältniscodes `E`, `P`, `N`.** Im Referenzdokument verteilen sich
   83,7 ha auf `P`, 15,5 ha auf `E`, 0,9 ha auf `N` und 0,1 ha auf Zeilen ohne Angabe.
   Eine Quelle, die diese Codes definiert, wurde nicht gefunden. Sie werden gezählt und
   als Rohcode ausgewiesen — **nicht** als Eigentums- oder Pachtquote. Der Unterschied
   ist der zwischen einer belegten und einer erfundenen Kennzahl.
2. Ob `Rechtsverhältnis` fehlen **darf** oder ob das auf eine Lücke hinweist.
3. Ob `KG ?, Grundstück ?` einen Erfassungsrückstand bedeutet oder einen regulären
   Zustand (z. B. öffentliches Gut).
4. Ob die Summenzeile immer die Nettosumme meint.

## Was noch aussteht

**Die geometrische Verschneidung.** Dafür fehlen BEV-Grundstücksgeometrien (DKM) für die
vier Katastralgemeinden `51018`, `51020`, `51025`, `67211`. Ohne sie sind nicht
beantwortbar: Restflächen im geometrischen Sinn, Überlappungen zwischen Schlag und
Grundstücksgrenze, und die Frage, ob die im Dokument ausgewiesenen Teilflächen zur
tatsächlichen Lage passen.

Der Code dafür ist **nicht** vorbereitet, sondern bewusst offen: Ohne echte DKM-Daten
wäre jede Annahme über Attributnamen, Geometrietyp und CRS geraten.
