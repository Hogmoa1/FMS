# PLAN.md — `hofmanager-at-adapter` (Prototyp / Pitch-Artefakt)

> **Zweck dieses Dokuments:** Arbeitsauftrag für Claude Code zum Bau eines **eigenständigen,
> vorzeigbaren Prototyps**, der die Machbarkeit einer Österreich-Erweiterung von hofmanager+
> belegt. Es ist **kein** Plan zur Änderung des hofmanager+-Codes — dessen Stack, Architektur
> und Datenmodell sind mir unbekannt. Alles hier ist als **andockbarer Adapter** konzipiert.
>
> Status: Entwurf v0.1 · Autor: Jakob · Stand: 2026-07-27

---

## 0. Kontext & Werte-Anker

hofmanager+ (Jehle Agrarstruktur und Innovation GmbH, München) positioniert sich laut
öffentlicher Darstellung so:

| Wert / Claim | Quelle (öffentlich) | Konsequenz für diesen Prototyp |
|---|---|---|
| „Nicht aus dem Silicon Valley, sondern aus der landwirtschaftlichen Praxis" | Presseartikel Schwäbische, Juni 2026 | Jedes Feature muss an einem echten Betriebsvorgang belegt werden, nicht an einer Feature-Liste |
| DSGVO-konform, Server in der EU | hofmanager.plus / LandTageNord | Keine US-Cloud-Dienste, keine Drittanbieter-Analytics im Prototyp |
| Mobil, auch offline nutzbar | LandTageNord 2026 | Offline-first: lokale Persistenz + Sync-Queue, nicht nachträglich draufgesetzt |
| „In 24 h startklar" | hofmanager.plus | Onboarding-Zeit ist die Kernmetrik. AT-Import muss in **≤ 10 Minuten** durch sein |
| Entlastung des Betriebsleiters („Zettelwirtschaft", Wissen im Kopf) | Schwäbische / Jehle | Ziel ist Aufwandsreduktion, nicht Datenvollständigkeit um ihrer selbst willen |
| QR-Code-Zugriff auf Maschinendaten | LandTageNord 2026 | Muster übernehmen, nicht neu erfinden |

**Zusätzlicher, nicht verhandelbarer Eigenwert dieses Projekts:**
Rechtliche Angaben (Fristen, Grenzwerte, Auflagen) werden **niemals aus Modellwissen
generiert**, sondern ausschließlich aus versionierten, quellenbelegten Regeldateien geladen.
Jede angezeigte Frist trägt Quelle + Stand-Datum + Gültigkeitsjahr. Siehe §5 „Verbotene Aktionen".

---

## 1. Starting State

- Leeres Repository.
- Vorhandene, wiederverwendbare Assets aus eigenen Vorarbeiten (falls verfügbar):
  - `bev_mfa_workflow_v2.py` — PyQGIS: BEV-Kataster × eAMA-MFA-Verschneidung, CRS-Handling
  - `extract_grundstuecke.py` — PDF-Feldstücksliste → Grundstücksnummern je Katastralgemeinde
- Testdaten: **ausschließlich** anonymisierte/synthetische Daten. Keine echten Kundendaten,
  keine echten LFBIS-Betriebsnummern im Repo.
- **Kein** Zugriff auf hofmanager+-Code, -API oder -Datenbank. Nicht annehmen, dass es ihn gibt.

## 2. Target State

Ein lauffähiges Repo, das in einem 20-Minuten-Pitch Folgendes live zeigt:

1. **Import:** eAMA/MFA-XML-Export → normalisiertes Feldstück-/Schlag-Modell, in < 60 s.
2. **Katasterbrücke:** BEV-Grundstücke × MFA-Schläge verschnitten → Pacht-/Eigentums-Zuordnung
   je Schlag. *Das ist der Teil, den kein Wettbewerber sauber hat.*
3. **AT-Compliance-Kalender:** aus versionierten Regeldateien erzeugte Terminliste
   (ÖPUL-2023-Maßnahmen, Konditionalität, Aufzeichnungsfristen) — jede Zeile mit Quellenangabe.
4. **Terminologie-Layer:** `de-DE` ↔ `de-AT` Mapping als eigenständige, testbare Komponente.
5. **Ein Integrationskontrakt:** dokumentierte JSON-Schnittstelle, über die ein bestehendes
   FMS die AT-Daten übernehmen könnte — plus OpenAPI-Spec.

**Nicht Ziel:** eine zweite Ackerschlagkartei. Kein PSM-Live-Check, keine Düngeplanung,
keine AMA-Antragstellung. Diese Felder sind in AT besetzt (AgrarCommander, Farmdok,
farming.software, ÖDüPlanPlus) und binden dauerhaft Regulatorik-Pflegeaufwand.

---

## 3. Architektur (Vorgabe, nicht verhandelbar ohne Rückfrage)

```
hofmanager-at-adapter/
├── PLAN.md                     # dieses Dokument
├── CLAUDE.md                   # Arbeitsregeln für Claude Code
├── docs/
│   ├── glossar-de-at.md        # Terminologie DE↔AT, mit Belegen
│   ├── quellen.md              # jede Rechtsquelle mit URL + Abrufdatum
│   └── integrationskontrakt.md # wie ein FMS andockt
├── rules/                      # VERSIONIERTE REGELDATEN — keine Logik!
│   ├── at/2026/oepul.yaml
│   ├── at/2026/konditionalitaet.yaml
│   └── at/2026/aufzeichnungspflichten.yaml
├── src/
│   ├── import_ama/             # eAMA/MFA-XML → Domänenmodell
│   ├── kataster/               # BEV-Verschneidung (Portierung aus PyQGIS)
│   ├── compliance/             # Regel-Engine: liest rules/, erzeugt Termine
│   ├── locale/                 # de-AT Terminologie-Layer
│   └── api/                    # FastAPI, liefert den Integrationskontrakt
├── tests/
└── fixtures/                   # NUR synthetische Daten
```

**Technologie-Entscheidungen (falls nicht anders vorgegeben):**
- Python 3.12, FastAPI, Pydantic v2, GeoPandas/Shapely, pytest
- Keine Datenbank in Stufe 1 — SQLite erst ab M4, falls nötig
- CRS-Handling: siehe §5, Punkt „Koordinaten"

---

## 4. Meilensteine mit Checkpoints

> Nach **jedem** Meilenstein: kurzer Statusbericht (max. 10 Zeilen) + `git commit` +
> **Stopp und auf Freigabe warten**. Nicht selbstständig zum nächsten M springen.

### M0 — Fundament & Glossar
- Repo-Skelett, `pyproject.toml`, pytest, ruff, pre-commit
- `docs/glossar-de-at.md`: mindestens 30 Begriffspaare
  (z. B. Feldstück/Schlag-Systematik, Konditionalität vs. Cross Compliance, LFBIS vs.
  Betriebsnummer, SVS vs. SVLFG, ÖKL- vs. KTBL-Richtwerte, Landpachtgesetz vs.
  Landpachtverkehrsgesetz)
- **Jeder Eintrag mit Quelle.** Wo keine Quelle gefunden wird: Eintrag als `UNBELEGT`
  markieren, nicht raten.
- **Checkpoint:** Glossar liegt vor, Lücken sind explizit als Lücken markiert.

### M1 — eAMA/MFA-Import
- Parser für den eAMA-XML-Flächenexport → Pydantic-Modelle
  `Betrieb`, `Feldstueck`, `Schlag`, `Nutzungsart`, `Massnahme`
- Robust gegen Jahresversionen des Schemas: unbekannte Felder werden **erhalten**, nicht verworfen
- Validierung: Flächensummen, Geometrie-Gültigkeit, Duplikate
- **Checkpoint:** `pytest tests/test_import_ama.py` grün gegen ≥ 3 synthetische Fixtures,
  darunter ein absichtlich fehlerhaftes.

### M2 — Katasterbrücke (der eigentliche Differenzierer)
- Portierung der PyQGIS-Logik auf reines GeoPandas/Shapely (keine QGIS-Abhängigkeit)
- Verschneidung BEV-Grundstücke × MFA-Schläge; Dissolve nach FSNR + HBNR
- Ausgabe je Schlag: Grundstücksliste, Eigentums-/Pachtanteil, Restflächen-Warnung
- **Koordinaten:** Vor jeder Transformation prüfen, wofür die Daten gedacht sind.
  Für Lenksysteme: MGI/GK → ETRS89 **über das BEV-NTv2-Grid (GIS-Grid 2021)**, kein
  direkter 7-Parameter-Ansatz. Für Emlid/RTK-Workflows: Original-CRS beibehalten.
  Im Zweifel: **fragen, nicht annehmen.**
- **Checkpoint:** Flächenabweichung Kataster vs. MFA je Schlag als Report; Fälle > 5 %
  werden gelistet statt stillschweigend geglättet.

### M3 — Compliance-Kalender
- Regel-Engine liest `rules/at/2026/*.yaml` und erzeugt datierte Termine je Betrieb
- Schema jeder Regel: `id, titel, gilt_fuer (Maßnahme/Nutzung), frist, quelle_url,
  quelle_stand, gueltig_ab, gueltig_bis, unsicherheit`
- Regeln ohne `quelle_url` werden von der Engine **abgelehnt** (harter Fehler, kein Warning)
- UI/CLI zeigt bei jedem Termin die Quelle an
- **Checkpoint:** Engine wirft nachweislich einen Fehler bei einer quellenlosen Regel.

### M4 — Terminologie-Layer
- `de-AT`-Locale als austauschbare Ressource, nicht hartkodiert
- Test, der prüft: kein deutscher Begriff aus der Sperrliste erscheint in der AT-Ausgabe
- **Checkpoint:** Umschalten `de-DE` ↔ `de-AT` ändert die gesamte Oberfläche konsistent.

### M5 — Integrationskontrakt & API
- FastAPI mit `/betrieb`, `/feldstuecke`, `/schlaege`, `/termine`, `/kataster-report`
- OpenAPI-Spec generiert; `docs/integrationskontrakt.md` erklärt in Prosa, was ein
  bestehendes FMS konsumieren müsste — **explizit mit der Annahme, dass die
  hofmanager+-Architektur unbekannt ist**
- **Checkpoint:** Ein fremder Entwickler könnte anhand des Dokuments andocken.

### M6 — Pitch-Artefakte
- `demo.sh`: Import → Verschneidung → Kalender in einem Durchlauf, < 3 Minuten
- Ein einseitiges Ergebnis-PDF/HTML pro Betrieb (Schlagliste + Kataster + Termine)
- Aufwandsschätzung für die echte Integration, **mit ausgewiesenen Unsicherheiten**
- **Checkpoint:** Demo läuft auf einem frischen Rechner nach `git clone` + einem Befehl.

---

## 5. Erlaubte / verbotene Aktionen

**Erlaubt**
- Anlegen und Ändern von Dateien unterhalb des Repo-Roots
- Installation von Paketen aus PyPI
- Refactoring innerhalb eines Meilensteins

**Verboten — ohne Rückfrage niemals**
- ❌ **Rechtliche Inhalte erfinden.** Keine Frist, kein Grenzwert, keine ÖPUL-Auflage,
  keine Paragrafennummer aus dem Gedächtnis. Nur aus `rules/` mit Quelle. Fehlt die
  Quelle: `TODO-QUELLE` eintragen und im Statusbericht melden.
- ❌ Erfundene URLs, Normen-Nummern oder Behörden-Schnittstellen in `docs/quellen.md`.
- ❌ Automatisiertes Einloggen oder Scrapen von eAMA/AMA-Portalen. Import erfolgt
  ausschließlich über vom Nutzer manuell exportierte Dateien.
- ❌ Echte Betriebsdaten, LFBIS-Nummern, Klientennamen oder PINs im Repo — auch nicht in
  Fixtures, auch nicht in Kommentaren.
- ❌ Nachbau von Ackerschlagkartei-Funktionen (PSM-Check, Düngeplanung, AMA-Antrag).
  Ausdrücklich ausgeklammert, siehe §2.
- ❌ Annahmen über den hofmanager+-Stack (Sprache, DB, Auth, Multi-Tenancy). Wo eine
  Annahme unvermeidlich ist: als `ANNAHME:` kommentieren und im Statusbericht auflisten.
- ❌ Koordinatentransformationen ohne geklärten Verwendungszweck (Lenksystem vs. RTK).

## 6. Stopp-Bedingungen

Sofort anhalten und fragen, wenn:
- eine Rechtsquelle nicht auffindbar ist und die Regel trotzdem gebraucht wird
- das eAMA-XML-Schema von den Fixtures abweicht und geraten werden müsste
- eine Architekturentscheidung nötig wird, die über §3 hinausgeht
- ein Meilenstein-Checkpoint fehlschlägt (nicht „irgendwie grün machen")
- mehr als 3 aufeinanderfolgende Testläufe fehlschlagen

## 7. Definition of Done

- [ ] `git clone` + ein Befehl → Demo läuft
- [ ] Alle Tests grün, Coverage der Kernmodule ≥ 70 %
- [ ] `docs/quellen.md` enthält für **jede** Regel eine erreichbare URL + Abrufdatum
- [ ] `ANNAHME:`-Liste vollständig im README
- [ ] Kein Personenbezug im Repo (Prüfskript vorhanden)
- [ ] Aufwandsschätzung für echte Integration liegt vor, mit Bandbreite statt Punktwert

---

## 8. Offene Punkte vor Projektstart (nicht von Claude Code zu klären)

1. **ARPU pro AT-Kunde und Jahr** — ohne diese Zahl ist jeder Prozentsatz unverhandelbar
2. Attribution: Gebietsmodell (alle AT-Kunden) vs. Vermittlungsmodell (nur selbst gebrachte)
3. Laufzeit der Beteiligung: Kundenlebensdauer vs. Deckelung auf 12/24 Monate
4. IP-/Verwertungsrechte am Prototyp und an `rules/`
5. Ob hofmanager+ überhaupt mandantenfähig/mehrsprachig gebaut ist
6. Haftungsbegrenzung (siehe §9.5) — vor dem ersten Kunden zu klären, nicht danach

---

## 9. Wartung & Leistungsumfang (Verhandlungsgrundlage)

> Dieser Abschnitt ist **kein Arbeitsauftrag an Claude Code**, sondern die Basis für die
> Vertragsverhandlung. Er beschreibt, was dauerhaft geleistet wird — und was nicht.

### 9.1 Leistungen im Wartungsumfang
- **Jährliches Regulatorik-Update** zum ÖPUL-/Antragszyklus: Einarbeitung geänderter Auflagen,
  Fristen und Grenzwerte in `rules/at/<jahr>/*.yaml`, inkl. Quellenprüfung
- **Hotfix-Fenster** bei unterjährigen Änderungen (z. B. kurzfristige AMA-Vorgaben)
- **Schema-Nachführung** bei geänderten eAMA-Exportformaten
- **Nachführung BEV-Datenformate** und Transformationsgrids
- **2nd-Level-Support** ausschließlich für AT-spezifische Fragen (Import, Kataster, Termine)

### 9.2 Ausdrücklich NICHT im Umfang
- ❌ 1st-Level-Endkundensupport — bleibt bei hofmanager+
- ❌ Rechts-, Förder- oder Steuerberatung jeder Art
- ❌ Schulungen, Webinare, Messebetreuung (separat zu beauftragen)
- ❌ Individuelle Anpassungen für einzelne Betriebe
- ❌ Bereitschaft außerhalb definierter Zeiten, kein 24/7

### 9.3 Reaktionszeiten (Vorschlag)
| Kategorie | Beispiel | Reaktion | Lösung |
|---|---|---|---|
| Kritisch | Import produziert falsche Flächen | 1 Werktag | 5 Werktage |
| Hoch | Frist im Kalender fehlt/falsch | 3 Werktage | 10 Werktage |
| Normal | Darstellungsfehler, Terminologie | 10 Werktage | nächstes Release |

### 9.4 Abwesenheit und Übergabe
- Planbare Abwesenheit (Praktikum, Auslandsaufenthalt) wird **60 Tage vorher** angezeigt;
  in dieser Zeit gilt nur die Kategorie „Kritisch"
- Kündigung mit 90 Tagen Frist, danach **dokumentierte Übergabe**: `rules/` und `docs/`
  sind bewusst so gebaut, dass ein Dritter sie ohne mich weiterführen kann
- Keine unbefristete Verpflichtung ohne Vergütung — Wartung endet mit der Wartungspauschale

### 9.5 Haftung — kritisch
Der Compliance-Kalender ist ein **Erinnerungswerkzeug, keine Rechtsauskunft**. Eine versäumte
ÖPUL-Frist kann beim Betrieb zu Prämienverlust in fünfstelliger Höhe führen. Erforderlich:
- Sichtbarer Haftungsausschluss in der Anwendung, bei jedem Termin
- Vertragliche Haftungsbegrenzung auf die im Vorjahr erhaltene Vergütung
- Klarstellung, dass die Verantwortung für Antrag und Einhaltung beim Betrieb bleibt

**Ohne diese drei Punkte sollte der Compliance-Kalender nicht ausgeliefert werden.**

---

## 10. Aufwandsschätzung

> Bandbreiten, keine Punktwerte. Grundlage: Erfahrung mit vergleichbaren GIS-/Import-Workflows.
> Die Unsicherheit ist real — insbesondere M2 und M3 können deutlich abweichen.

### 10.1 Aufbau (einmalig)
| Meilenstein | Stunden (min–max) | Haupttreiber der Unsicherheit |
|---|---|---|
| M0 Fundament & Glossar | 20 – 35 | Quellenlage bei AT-Fachbegriffen |
| M1 eAMA/MFA-Import | 40 – 70 | Schema-Varianten über Antragsjahre |
| M2 Katasterbrücke | 50 – 90 | Portierung PyQGIS → GeoPandas, NTv2-Handling |
| M3 Compliance-Kalender | 45 – 80 | davon 25–45 h reine **Quellenrecherche**, kein Code |
| M4 Terminologie-Layer | 15 – 25 | gering |
| M5 Integrationskontrakt & API | 25 – 40 | hängt an unbekannter Gegenseite |
| M6 Pitch-Artefakte | 15 – 25 | gering |
| **Zwischensumme** | **210 – 365** | |
| Puffer (unbekannte hofmanager+-Architektur) | +25 % | |
| **Gesamt** | **≈ 260 – 455 h** | |

### 10.2 Laufende Pflege (jährlich)
| Position | Stunden/Jahr |
|---|---|
| ÖPUL-/Konditionalitäts-Update inkl. Quellenprüfung | 25 – 45 |
| eAMA-Schemaänderungen | 8 – 20 |
| BEV-Formate / Grid-Updates | 5 – 15 |
| **Sockel unabhängig von Kundenzahl** | **40 – 80** |
| 2nd-Level-Support je aktivem Kunden | 1 – 3 je Kunde |

**Rechenbeispiel für die Verhandlung:** Bei 40 aktiven AT-Kunden ergeben sich
40–80 h Sockel + 40–120 h Support = **80–200 h/Jahr**. Die Wartungspauschale muss diesen
Korridor decken, sonst arbeitet die Pflege dauerhaft gegen null.

### 10.3 Was diese Schätzung nicht enthält
Vertrieb, Onboarding der Pilotbetriebe, Messeauftritte, Vertragsverhandlung, Steuer- und
Rechtsberatung. Diese Positionen sind erfahrungsgemäß **größer als die Entwicklung selbst**
und gehören separat kalkuliert.
