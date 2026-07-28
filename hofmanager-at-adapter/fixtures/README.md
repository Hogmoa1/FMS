# `fixtures/` — ausschließlich synthetische Daten

**Hier liegen keine echten Betriebsdaten.** Keine echten LFBIS-Betriebsnummern, keine
echten Feldstücksbezeichnungen, keine echten Koordinaten (PLAN.md §5).

Die Struktur der Dateien ist an einem realen eAMA-Export nachgebildet, der **außerhalb
dieses Repositorys** als Schemareferenz diente und dort verblieben ist. Was aus ihm
übernommen wurde, ist ausschließlich die *Form*: Elementnamen, Verschachtelung,
Optionalität, Kodierung. Alle Werte sind erfunden.

Verwendete synthetische Betriebsnummern: `9000001` (Hauptbetrieb), `9000002` (Alm).
Sie stehen in der Ausnahmeliste von `scripts/check_no_personal_data.py`; jede andere
siebenstellige Zahl neben dem Wort „Betriebsnummer" lässt die Prüfung weiterhin anschlagen.

## Bestand

| Datei | Kodierung | Zweck |
|---|---|---|
| `mfa_minimal.xml` | UTF-8 | kleinster gültiger Export: ein Feldstück, ein Schlag, Flächen stimmen überein |
| `mfa_typisch.xml` | ISO-8859-1 | bildet die Vielfalt des Referenzexports ab: zweite Betriebsnummer (Alm), gleiche Feldstücksnummer unter beiden Betriebsnummern, Innenring, Punktgeometrie ohne Fläche, `codes`, `begruenungsvariante`, Alm-Zusatzfelder, Umlaute |
| `mfa_folgejahr_unbekannte_felder.xml` | UTF-8 | simuliert ein künftiges Antragsjahr: angehobener Namensraum und unbekannte Elemente auf allen drei Ebenen. Prüft die Zusage „unbekannte Felder werden erhalten" |
| `mfa_fehlerhaft.xml` | UTF-8 | absichtlich fehlerhaft: Flächenabweichung, Netto über Brutto, doppelte Schlagnummer, nicht geschlossener Ring, sich selbst schneidendes Polygon |

Die Geometrien sind bewusst einfache Rechtecke mit runden Koordinaten, damit sich
Flächen im Test von Hand nachrechnen lassen. Das `srsName`-Attribut wird aus dem
Referenzexport übernommen, weil der Adapter das Quell-CRS unverändert durchreicht —
umgerechnet wird nichts (PLAN.md §5, „Koordinaten").
