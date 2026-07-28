# Glossar `de-DE` ↔ `de-AT`

> **Zweck.** Die Begriffe, an denen ein deutsches FMS in Österreich zuerst scheitert — nicht
> weil die Fachlogik fehlt, sondern weil die Oberfläche und die Datenfelder anders heißen.
> Dieses Dokument ist die Quelle der Wahrheit für den Terminologie-Layer (M4). Es wird von
> `src/hofmanager_at_adapter/locale/glossar.py` maschinell gelesen; die Tabellenstruktur ist
> deshalb Vertrag, nicht Kosmetik.
>
> **Belegregel (PLAN.md §5).** Jede Zeile trägt in der Spalte „Quellen" mindestens eine ID aus
> `docs/quellen.md` oder das Wort `UNBELEGT`. Wo eine Seite des Begriffspaars nicht belegt
> werden konnte, steht `UNBELEGT` **in der jeweiligen Zelle** — es wird nicht geraten und nicht
> aus Modellwissen ergänzt.
>
> **Einschränkung zum aktuellen Stand (2026-07-27).** Alle Quellen stehen auf Status `INDEX`
> (URL aus Suchtreffer, Dokument nicht geöffnet — der Egress-Proxy des Entwicklungscontainers
> blockiert sämtliche Behördenhosts mit `403`). Die Spalte „Erläuterung" gibt deshalb nur
> wieder, was aus den Suchtreffer-Auszügen hervorgeht. Sie ist bewusst dünn. Nach dem ersten
> Lauf in einer Umgebung mit freiem Netzzugang ist sie zu vertiefen — siehe `docs/quellen.md`.

## Lesehilfe

- **`UNBELEGT`** — Begriff oder Entsprechung konnte nicht belegt werden. Offener Punkt, kein Fehler.
- **Sekundärquelle** (`Q-WIKI-*`) — nur als Hilfsbeleg zugelassen, nie als alleiniger Beleg für
  einen Rechtsinhalt. Für Terminologie akzeptiert, für Fristen und Grenzwerte nicht.
- Die AT-Spalte ist die Zielsprache des Adapters. Die Sperrliste für M4 leitet sich aus der
  DE-Spalte ab.

## Begriffspaare

| Nr. | de-DE (Deutschland) | de-AT (Österreich) | Erläuterung / Abgrenzung | Quellen |
|---|---|---|---|---|
| 1 | Sammelantrag | Mehrfachantrag (MFA) | Der jährliche Flächenantrag. AT: „Mehrfachantrag", DE: „Sammelantrag". | `Q-SLA-AUSF`, `Q-AMA-MFA-2026` |
| 2 | InVeKoS | INVEKOS | Integriertes Verwaltungs- und Kontrollsystem. Gleiche Sache, unterschiedliche Schreibweise in den amtlichen Quellen. | `Q-SMUL-GIS`, `Q-BML-INVEKOS` |
| 3 | Feldblock (FLIK) | Feldstück (FS) | DE: zusammenhängende, von dauerhaften Grenzen umgebene Fläche eines oder mehrerer Bewirtschafter, bundesweit einheitlicher 16-stelliger Flächenidentifikator FLIK. AT: Referenzeinheit heißt Feldstück. Ob die Bildungsregeln deckungsgleich sind: `UNBELEGT`. | `Q-LWK-NRW-FB`, `Q-WIKI-FELDBLOCK`, `Q-AMA-MFA-MB` |
| 4 | Schlag | Schlag | DE: zusammenhängende bewirtschaftete Fläche, die mit einer Kulturart bestellt oder aus der Produktion genommen ist. Begriff existiert in beiden Ländern, sitzt aber in unterschiedlicher Hierarchie (AT: unter dem Feldstück). | `Q-SLA-AUSF`, `Q-AMA-MFA-MB` |
| 5 | Teilschlag (a, b, c …) | Schlag (unterhalb des Feldstücks) | DE: Unterteilung eines Schlags, z. B. wenn nicht die ganze Fläche für eine Agrarumweltmaßnahme beantragt wird; jeder Schlag hat mindestens den Teilschlag „a". AT: Im beobachteten Export gibt es **keine** dritte Ebene — die Unterteilung erfolgt bereits durch den Schlag innerhalb des Feldstücks. Ob ein Bedarf an einer dritten Ebene fachlich besteht: `UNBELEGT`. | `Q-SLA-AUSF`, `Q-REF-EAMA-2026` |
| 6 | Flächenverzeichnis | Feldstücksliste | DE: Anlage zum Sammelantrag mit der Aufstellung der Schläge. AT: Der eAMA-Flächenexport trägt das Wurzelelement `<feldstuecksliste>`; die Bezeichnung ist damit am Artefakt selbst belegt. Ob beide Dokumente denselben Zweck erfüllen: `UNBELEGT`. | `Q-LWK-NRW-FV`, `Q-REF-EAMA-2026` |
| 7 | Kulturart / Nutzungscode | Feldstücknutzungsart / Schlagnutzungsart | AT unterscheidet zwei Ebenen von Nutzungsarten mit **getrennten** Codelisten: Buchstaben am Feldstück (`A`, `G`, `L`, `S`), dreistellige Zahlen am Schlag. Im Export sind es zwei verschiedene Felder. DE-Entsprechung der Zweistufigkeit: `UNBELEGT`. | `Q-AMA-MFA-MB`, `Q-REF-EAMA-2026` |
| 8 | Zwischenfrucht | Begrünung / Begrünungsvariante | AT führt Begrünungsvarianten als eigene Codeliste im MFA-Umfeld. Die inhaltliche Deckungsgleichheit mit dem DE-Begriff „Zwischenfrucht" ist `UNBELEGT`. | `Q-AMA-MFA-MB` |
| 9 | InVeKoS-Online-GIS / ANDI | INVEKOS-GIS | Die GIS-Anwendung zur Flächenerfassung. DE länderspezifisch (z. B. ANDI in Niedersachsen, InVeKoS Online GIS in Sachsen), AT bundesweit einheitlich. | `Q-SLA-ANDI`, `Q-SMUL-GIS`, `Q-AMA-GIS` |
| 10 | Antragsportal des Landes | eAMA | AT: ein Bundesportal (`eama.at`) als Zugang zu INVEKOS-GIS. DE: je Bundesland ein eigenes Portal. | `Q-SLA-ANDI`, `Q-AMA-GIS`, `Q-LKO-EAMA-LEITF` |
| 11 | `UNBELEGT` | Hofkarte | AT: kartografische Unterlage mit Orthofoto und Feldstücksgeometrien, aus eAMA druckbar. DE-Entsprechung nicht belegt. | `Q-LKO-EAMA-LEITF`, `Q-AMA-GIS-HB` |
| 12 | Cross Compliance | Konditionalität | Der Begriff der GAP-Periode ab 2023 lautet in AT „Konditionalität"; die AMA führt dazu ein eigenes jährliches Merkblatt. DE-seitige Begriffsverwendung ab 2023: `UNBELEGT`. | `Q-AMA-KOND-2026` |
| 13 | Öko-Regelungen | Öko-Regelungen | Interventionen nach Art. 31 der GAP-Strategieplan-Verordnung. In AT über die Sonderrichtlinie ÖPUL 2023 mit umgesetzt. | `Q-BML-OEPUL-SRL`, `Q-BML-OEPUL-LP` |
| 14 | Agrarumweltmaßnahmen (AUKM) | ÖPUL 2023 | AT bündelt Agrarumweltmaßnahmen (Art. 70), Öko-Regelungen (Art. 31) und Natura-2000-/WRRL-Zahlungen (Art. 72) in einem nationalen Programm mit einer Sonderrichtlinie. | `Q-BML-OEPUL-SRL`, `Q-BML-OEPUL-SP` |
| 15 | `UNBELEGT` | Ausgleichszulage (AZ) | AT: Zahlung für Gebiete mit naturbedingten oder anderen spezifischen Benachteiligungen, eigenes AMA-Merkblatt. DE-Bezeichnung nicht belegt. | `Q-AMA-AZ-2024` |
| 16 | Liegenschaftskataster / ALKIS | Kataster / Digitale Katastralmappe (DKM) | AT: DKM ist der grafische Datenbestand des Katasters im Landesvermessungs-Koordinatensystem, katastralgemeindeweise geführt. DE: ALKIS als bundesweit einheitliches digitales Kataster der Landesvermessungsverwaltungen. | `Q-BEV-DKM`, `Q-ADV-LK`, `Q-LGL-ALKIS` |
| 17 | Gemarkung | Katastralgemeinde (KG) | Die räumliche Ordnungseinheit des Katasters. Im Katasterservice des BEV ist die Katastralgemeinde eigenes Suchkriterium. | `Q-BEV-KATSERVICE`, `Q-LGL-ALKIS` |
| 18 | Flurstück / Flurstücksnummer | Grundstück / Grundstücksnummer | Die Buchungseinheit des Katasters. AT: Suche und Anzeige über Grundstücksnummer; DE: Flurstück als durch Grenzlinie umschlossener Teil der Erdoberfläche mit Nummer. | `Q-BEV-KATSERVICE`, `Q-BEV-KAT-ERL`, `Q-LGL-ALKIS` |
| 19 | Vermessungsverwaltungen der Länder (AdV) | Bundesamt für Eich- und Vermessungswesen (BEV) | AT: eine Bundesbehörde. DE: Länderzuständigkeit, bundesweit koordiniert über die AdV. | `Q-BEV-KATSERVICE`, `Q-ADV-LK` |
| 20 | `UNBELEGT` | GIS-Grid / GIS-Grid 2021 | AT: NTv2-basiertes Transformationsgitter des BEV zwischen MGI und ETRS89; GIS-Grid 2021 beruht laut BEV auf 56.281 Festpunkten. Für M2 maßgeblich (PLAN.md §5, „Koordinaten"). DE-Pendant nicht belegt. | `Q-BEV-GISGRID`, `Q-BEV-GISGRID-2021`, `Q-BEV-ETRS89-MGI` |
| 21 | `UNBELEGT` | MGI (Militärgeographisches Institut) | AT: nationales Bezugssystem der Landesvermessung, aus dem in ETRS89 transformiert wird. DE-Pendant (Bezugssystem der Landesvermessung) nicht belegt. | `Q-BEV-GISGRID` |
| 22 | `UNBELEGT` | LFBIS-Betriebsnummer | AT: siebenstellige Nummer mit Prüfziffer, von Statistik Austria vergeben und geführt, eindeutige bundesweite Kennung eines land-/forstwirtschaftlichen Betriebs. DE-Betriebsnummer nicht belegt. **Für den Import ist dies der Betriebs-Primärschlüssel.** | `Q-STAT-LFBIS-PDF`, `Q-STAT-LFR`, `Q-WIKI-LFBIS` |
| 23 | SVLFG | SVS | Sozialversicherungsträger. DE: SVLFG (Kassel), seit 01.01.2013 bundesunmittelbare Körperschaft. AT: SVS, seit 01.01.2020 aus SVB und SVA hervorgegangen. | `Q-DE-SVLFG`, `Q-DE-SVLFGG`, `Q-SVS` |
| 24 | LUV / AdL / LKV / LPV | Pflichtversicherung nach dem BSVG | DE: landwirtschaftliche Unfallversicherung, Alterssicherung der Landwirte, Kranken- und Pflegeversicherung unter einem Dach. AT: Pflichtversicherung der Bäuerinnen und Bauern nach dem Bauern-Sozialversicherungsgesetz, Träger ist die SVS. | `Q-DE-SVLFG`, `Q-SVS` |
| 25 | KTBL-Datensammlung Betriebsplanung | ÖKL-Richtwerte für die Maschinenselbstkosten | Kalkulationsgrundlagen für Maschinenkosten. AT: ÖKL-Richtwerte, jährlich, unverbindlich, für über 1.700 Maschinen in €/h ohne USt. DE: KTBL-Datensammlung, seit 1969 zweijährlich. Die ÖKL-Werte greifen laut ÖKL u. a. auf KTBL-Daten zurück. | `Q-OEKL-RW`, `Q-OEKL-BER`, `Q-LKO-OEKL2026`, `Q-KTBL-PRESSE`, `Q-WIKI-KTBL-DS` |
| 26 | Landpachtverkehrsgesetz (LPachtVG) | Landpachtgesetz (LPG) | **Nicht verwechseln.** Zwei verschiedene Gesetze mit ähnlichem Namen. DE: LPachtVG, Anzeige und Beanstandung von Landpachtverträgen. AT: Landpachtgesetz, konsolidiert im RIS. Inhaltlicher Vergleich: `UNBELEGT`. | `Q-DE-LPACHTVG`, `Q-RIS-LPG` |
| 27 | Düngeverordnung (DüV) | Nitrat-Aktionsprogramm-Verordnung (NAPV) | Nationale Umsetzung der EU-Nitratrichtlinie 91/676/EWG. Unterschiedliche Rechtsakte, unterschiedliche Fristen. **Keine Regel aus der einen darf auf die andere übertragen werden.** | `Q-DE-DUEV`, `Q-RIS-NAPV`, `Q-NOE-NAPV`, `Q-LKNOE-NAPV` |
| 28 | HI-Tier | VIS (Verbrauchergesundheits-/Veterinärinformationssystem) | Tierdatenbank / Tierhaltungsregister. DE: HI-Tier, zentral betrieben. AT: VIS, im Auftrag des Ministeriums von Statistik Austria betrieben; Tierhaltungen sind dort zu melden. | `Q-DE-HITIER`, `Q-STAT-VIS`, `Q-VGH-VIS`, `Q-BIOS-VIS` |
| 29 | Pflanzenschutz-Sachkundenachweis | Pflanzenschutz-Sachkundeausweis | Nachweis der Sachkunde für Anwendung, Abgabe und Beratung. DE: bundesweit einheitliche Karte mit regelmäßiger Fortbildungspflicht. AT: Ausstellung länderweise geregelt (Beispiel Oberösterreich: Bodenschutzgesetz), Beantragung u. a. über die Landwirtschaftskammer. | `Q-LFL-SKN`, `Q-LKNOE-SKN`, `Q-AGES-SKN`, `Q-OOE-PSM` |
| 30 | Bodenwertzahl / Ackerzahl | Bodenklimazahl (BKZ) | Verhältniszahl zur Ertragsfähigkeit im Rahmen der Bodenschätzung. AT: Bodenklimazahl zwischen 1 und 100, bezogen auf den ertragsfähigsten Boden Österreichs. DE: Bodenwertzahl, aus der unter Einbeziehung von Standortfaktoren die Ackerzahl abgeleitet wird. Beide beruhen auf Sekundärquellen — **vor produktiver Nutzung durch Primärquelle ersetzen.** | `Q-WIKI-BKZ`, `Q-WIKI-BWZ`, `Q-BEV-BODENSCH`, `Q-BMF-BODENSCH` |
| 31 | `UNBELEGT` | Bodenschätzung (Finanzamt / BEV) | AT: das örtliche Finanzamt führt die Bodenschätzung durch; Ergebnis ist die Bodenklimazahl. Grundlage der Einheitsbewertung des land- und forstwirtschaftlichen Vermögens. DE-Zuständigkeit nicht belegt. | `Q-BMF-BODENSCH`, `Q-BEV-BODENSCH`, `Q-WIKI-BKZ` |
| 32 | Landwirtschaftskammer (Landesebene) | Landwirtschaftskammer (LK Österreich / Länderkammern) | Namensgleich, Aufbau unterschiedlich. In beiden Ländern zugleich Beratungs- und teilweise Antragsstelle. | `Q-LWK-NRW-FB`, `Q-LKO-OEKL2026` |
| 33 | BMLEH (Bundesministerium) | BMLUK (Bundesministerium) | Das jeweils fachlich zuständige Bundesministerium. Ressortzuschnitte und Kürzel ändern sich über Legislaturperioden — im Adapter nie hartkodieren. | `Q-DE-BMLEH`, `Q-BML-OEPUL-SP` |
| 34 | `UNBELEGT` | Agrarmarkt Austria (AMA) | AT: eine bundesweite Zahlstelle, wickelt INVEKOS-Zahlungen aus EU-, Bundes- und Landesmitteln ab. DE: Zuständigkeit auf Länderebene, eine bundesweit gleichwertige Stelle ist nicht belegt. | `Q-AMA-GIS`, `Q-BML-INVEKOS` |
| 35 | `UNBELEGT` | Alm / Almfutterfläche | AT: eigene Flächenkategorie mit eigener Flächenreferenz, ab der GAP-Periode 2023 nach neuem System ermittelt. DE-Entsprechung nicht belegt. **Für den Import relevant: Almflächen sind kein gewöhnliches Grünland.** | `Q-AMA-ALM-INFO`, `Q-KTN-ALM` |
| 36 | `UNBELEGT` | Hutweide | AT: eigene Schlagnutzungsart neben Dauerweide und Mähwiese/-weide; wird laut LK Kärnten in der Futterflächenberechnung nur zur Hälfte angerechnet. DE-Entsprechung nicht belegt. | `Q-KTN-ALM`, `Q-AMA-AZ-2024` |
| 37 | `UNBELEGT` | Alm-/Weidemeldung (Rinder) | AT: eigene Meldung mit eigenem AMA-Merkblatt, gekoppelt an Almauftrieb. DE-Entsprechung nicht belegt. | `Q-AMA-ALM-RIND` |
| 38 | `UNBELEGT` | RGVE (raufutterverzehrende Großvieheinheit) | AT: Bezugsgröße der Almfutterflächenberechnung. Ob die DE-Größe „GV/RGV" identisch definiert ist: `UNBELEGT`. | `Q-KTN-ALM`, `Q-AMA-ALM-INFO` |

## Offene Punkte aus diesem Glossar

Diese Lücken sind bewusst offen und gehören auf die Recherche-Liste vor M1/M3:

1. ~~AT-Entsprechung zum Teilschlag (Zeile 5) und zum Flächenverzeichnis (Zeile 6)~~ — durch den
   beobachteten Export (`Q-REF-EAMA-2026`, M1) geklärt: keine dritte Ebene, und die AT-Bezeichnung
   lautet „Feldstücksliste". Offen bleibt, ob DE-Teilschlag und AT-Schlag denselben Zweck erfüllen.
2. **Bildungsregeln Feldblock vs. Feldstück** (Zeile 3). Falls sie abweichen, verschiebt das die
   Kataster-Verschneidung in M2 systematisch, nicht zufällig.
3. **Zweistufigkeit der Nutzungsarten** (Zeile 7) — durch den Export bestätigt und damit die erste
   harte Anforderung an das Zielmodell eines DE-FMS. Steht als Frage 1 im Integrationskontrakt (M5).
4. **Begrünung vs. Zwischenfrucht** (Zeile 8). Terminologisch nah, förderrechtlich vermutlich
   nicht deckungsgleich — bis zum Beleg getrennt halten.
5. **Bodenklimazahl / Bodenwertzahl** (Zeile 30, 31) stützen sich auf Wikipedia. Für ein
   Pitch-Glossar tragbar, für eine Berechnung nicht.
6. **Alle 38 Zeilen** stützen sich auf Quellen im Status `INDEX`. Das Glossar ist damit als
   Pitch- und Strukturartefakt belastbar, als Grundlage für Fristen und Grenzwerte nicht.
   Diese Trennung ist der Kern von PLAN.md §5 und wird in M3 durch die Regel-Engine erzwungen.
