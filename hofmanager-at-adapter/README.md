# hofmanager-at-adapter

Prototyp eines **andockbaren Österreich-Adapters** für ein bestehendes
Farm-Management-System. Zweck ist der Machbarkeitsnachweis in einem 20-Minuten-Pitch,
nicht ein Produkt. Der vollständige Arbeitsauftrag steht in [`PLAN.md`](PLAN.md).

**Stand: M0 (Fundament & Glossar), M1 (eAMA/MFA-Import) und M2 (Katasterbrücke, teilweise) abgeschlossen. M3–M6 offen.**

## Was der Adapter ist — und was nicht

Er übersetzt österreichische Agrarstrukturdaten in ein Modell, das ein bestehendes FMS
konsumieren kann: eAMA/MFA-Import, Kataster-Verschneidung, Compliance-Kalender,
Terminologie-Layer, dokumentierter Integrationskontrakt.

Er ist **keine** zweite Ackerschlagkartei. Kein PSM-Live-Check, keine Düngeplanung, keine
AMA-Antragstellung — diese Felder sind in Österreich besetzt und binden dauerhaft
Regulatorik-Pflegeaufwand (`PLAN.md` §2).

## Der nicht verhandelbare Teil

Rechtliche Angaben — Fristen, Grenzwerte, Auflagen — werden **niemals aus Modellwissen
erzeugt**. Sie stammen ausschließlich aus versionierten, quellenbelegten Regeldateien unter
`rules/`. Jede angezeigte Frist trägt Quelle, Stand-Datum und Gültigkeitsjahr. Ab M3 lehnt
die Regel-Engine eine Regel ohne `quelle_url` mit hartem Fehler ab.

Der Compliance-Kalender ist ein **Erinnerungswerkzeug, keine Rechtsauskunft** (`PLAN.md` §9.5).

## Einrichtung

```bash
python -m pip install -e ".[dev]"
pre-commit install
pytest
```

## Struktur

| Pfad | Inhalt | Meilenstein |
|---|---|---|
| `docs/glossar-de-at.md` | Terminologie DE↔AT, 38 Begriffspaare mit Belegen | M0 ✅ |
| `docs/quellen.md` | Quellenregister: jede Quelle mit ID, URL, Datum, Prüfstatus | M0 ✅ |
| `docs/eama-export-schema.md` | am Referenzexport abgelesene Struktur des Flächenexports | M1 ✅ |
| `docs/kataster-quelle-schema.md` | Struktur der Feldstücksliste mit Grundstücken, Abgleichergebnis | M2 ✅ |
| `docs/lenksystem.md` | Transformationsweg, Schutzmechanismus, offene Fragen | M2 ✅ |
| `docs/integrationskontrakt.md` | wie ein FMS andockt | M5 |
| `rules/at/<jahr>/*.yaml` | versionierte Regeldaten, **keine Logik** | M3 |
| `src/hofmanager_at_adapter/import_ama/` | eAMA/MFA-XML → Domänenmodell, mit Prüfung | M1 ✅ |
| `src/hofmanager_at_adapter/kataster/` | Grundstücksbezug, Flächenabgleich, Lenksystemexport | M2 ✅ (geometrische Verschneidung offen) |
| `src/hofmanager_at_adapter/compliance/` | Regel-Engine über `rules/` | M3 |
| `src/hofmanager_at_adapter/locale/` | Terminologie-Layer, liest das Glossar | M0 ✅ / M4 |
| `src/hofmanager_at_adapter/api/` | FastAPI, liefert den Integrationskontrakt | M5 |
| `scripts/check_quellen.py` | prüft alle Quellen-URLs auf Erreichbarkeit | M0 ✅ |
| `scripts/check_no_personal_data.py` | prüft das Repo auf Personenbezug | M0 ✅ |
| `fixtures/` | **nur** synthetische Exporte und Grundstückslisten | M1/M2 ✅ |

## `ANNAHME:`-Liste

`PLAN.md` §5 verlangt, jede unvermeidliche Annahme sichtbar zu führen. Stand M2:

| # | Annahme | Warum sie nötig war | Wie sie aufzulösen ist |
|---|---|---|---|
| A1 | Der Adapter liegt als eigenes Unterverzeichnis `hofmanager-at-adapter/` in einem bestehenden Repository, nicht in einem leeren eigenen Repo wie in `PLAN.md` §1 vorgesehen. | Der Arbeitsbereich enthielt bereits eine Next.js-Anwendung (`fms-app/`). Ein Verzeichnis ist die kleinste Abweichung; der Adapter bleibt vollständig eigenständig und teilt keine Werkzeugkette. | Entscheidung des Auftraggebers: belassen oder in ein eigenes Repository herauslösen. Ein Herauslösen kostet nichts, solange keine Querverweise entstehen — daher entstehen keine. |
| A2 | Python-Untergrenze ist 3.11, nicht 3.12 wie in `PLAN.md` §3. | Der Entwicklungscontainer stellt 3.11.15 bereit. | Es werden keine 3.12-only-Features verwendet. Sobald 3.12 verfügbar ist, genügt eine Änderung von `requires-python`. |
| A3 | Die Module aus `PLAN.md` §3 (`import_ama`, `kataster`, `compliance`, `locale`, `api`) liegen unter einem Paket `src/hofmanager_at_adapter/` statt direkt unter `src/`. | Ein Top-Level-Paket namens `locale` würde das gleichnamige Modul der Python-Standardbibliothek beschatten und wäre nicht importierbar. Die Verzeichnisnamen aus §3 bleiben unverändert; es kommt nur eine Paketebene hinzu. | Alternative wäre eine Umbenennung des Moduls (z. B. `terminologie`), was weiter von §3 abwiche. Rückfrage bei Bedarf. |
| A4 | ~~Die LFBIS-Betriebsnummer ist der Betriebs-Primärschlüssel.~~ **In M1 am Referenzexport widerlegt und ersetzt:** Ein Export enthält *mehrere* Betriebsnummern (die Alm trägt eine eigene), und Feldstücksnummern sind nur je Betriebsnummer eindeutig. Geschlüsselt wird auf das Paar `(betriebsnummer, nummer)`. | Der Export führt `hauptbetriebsnummer` **und** je Feldstück eine `betriebsnummer`. Im Referenzexport tragen zwei verschiedene Feldstücke die Nummer 2. | Erledigt. Die Konsequenz für die Gegenseite steht als Frage 2 in `docs/integrationskontrakt.md`. |
| A5 | Die vier Almfelder (`ln_anteil`, `kz_laerchenwiese_jn`, `flaeche_beschirmung`, `kz_keine_beschirmung_jn`) werden typisiert durchgereicht, aber **nicht gedeutet**. | Sie kamen im Referenzexport nur an Almschlägen vor. Ihre förderrechtliche Wirkung ist unbelegt; sie zu interpretieren wäre eine Rechtsaussage ohne Quelle. | Quellenrecherche in M3. Bis dahin erscheinen sie im Kontrakt als Rohwerte. |
| A6 | Das beobachtete Exportschema gilt als repräsentativ genug, um M1 darauf zu bauen. | Es lag genau **ein** Export eines Betriebs eines Antragsjahrs vor. Eine veröffentlichte XSD wurde nicht gefunden. | Vor dem ersten Pilotbetrieb zwei weitere Exporte anderer Betriebstypen gegenlesen (Weinbau/Spezialkulturen, Betrieb ohne Alm). Siehe `docs/eama-export-schema.md`, „Grenzen". |
| A7 | Die Rechtsverhältniscodes `E`, `P`, `N` werden **gezählt, aber nicht gedeutet**. Es entsteht keine Eigentums- oder Pachtquote. | `PLAN.md` M2 nennt als Ausgabe einen „Eigentums-/Pachtanteil". Eine Quelle, die die Codes definiert, wurde nicht gefunden — die naheliegende Lesart wäre geraten. | Eine Zeile im MFA-Merkblatt oder eine Auskunft der AMA genügt. Danach ist es eine Zuordnung von drei Codes, keine Codeänderung. |
| A8 | Der Lenksystemexport liefert **WGS 84** (`EPSG:4326`) als GeoJSON, erreicht über die Pflichtstation ETRS89. Ein direkter Weg wird nie gebaut. | Vorgabe des Auftraggebers. Der Umweg ist nicht Kosmetik: Direkt nach `EPSG:4326` meldet PROJ kein fehlendes Gitter und liefert einen Helmert-Weg — nur über ETRS89 lässt sich der Gitterzwang durchsetzen. | Erledigt. Offen bleibt das Dateiformat des Terminals, siehe `docs/lenksystem.md`, offene Frage 1. |
| A9 | Die geometrische Verschneidung mit BEV-Grundstücken ist **nicht** umgesetzt und auch nicht vorbereitet. | Es liegen keine DKM-Daten vor. Attributnamen, Geometrietyp und CRS eines DKM-Auszugs wären ohne Datei geraten. | DKM-Auszug für die Katastralgemeinden 51018, 51020, 51025, 67211 bereitstellen. |

Über hofmanager+ selbst — Sprache, Datenbank, Auth, Mandantenfähigkeit — wird **nichts**
angenommen. Der Adapter kennt kein Zielsystem, nur einen Kontrakt.

## Bekannte Einschränkung des aktuellen Stands

Alle Quellen in `docs/quellen.md` stehen auf Status `INDEX`: Die URLs stammen wörtlich aus
Suchtreffern, die Dokumente selbst konnten **nicht geöffnet** werden — der Egress-Proxy der
Entwicklungsumgebung lehnt sämtliche Behördenhosts (`ama.at`, `bev.gv.at`, `bmluk.gv.at`,
`ris.bka.gv.at`, `gesetze-im-internet.de`, `statistik.at`, …) mit `403` ab.

Praktische Folge: Das Glossar ist als Struktur- und Pitch-Artefakt belastbar, als Grundlage
für Fristen und Grenzwerte nicht. `scripts/check_quellen.py` löst das in einer Umgebung mit
freiem Netzzugang in einem Lauf auf und ist vor jeder Auslieferung zu fahren.

Davon unberührt ist `Q-REF-EAMA-2026`: der reale eAMA-Export, an dem M1 entwickelt wurde.
Er trägt den Status `BEOBACHTET` — unmittelbar nachgelesen, aber ein einzelnes Exemplar.
**Er liegt nicht im Repository und gehört auch nicht hinein** (PLAN.md §5); im Repo steht
nur die abgeleitete Strukturbeschreibung und synthetische Nachbauten. Dasselbe gilt für
`Q-REF-GRUNDSTUECKE-2026`, die Feldstücksliste mit Grundstücken — sie enthält zusätzlich
Namen und Grundstücksnummern.

Zwei weitere Dinge fehlen der Umgebung, nicht dem Code:

- **Die BEV-NTv2-Gitterdatei** für den Lenksystemexport. `cdn.proj.org` und `bev.gv.at`
  sind ebenfalls gesperrt. Der Export verweigert deshalb den Dienst, statt still auf einen
  Helmert-Ansatz auszuweichen — der Schutz ist getestet, der Transformationspfad selbst
  **nicht erprobt**. Siehe `docs/lenksystem.md`.
- **BEV-DKM-Geometrien** für die geometrische Verschneidung (Annahme A9).

## Definition of Done (`PLAN.md` §7)

- [ ] `git clone` + ein Befehl → Demo läuft *(M6)*
- [x] Alle Tests grün, Coverage der Kernmodule ≥ 70 % *(66 Tests grün, 90 % gesamt; `lenksystem` 67 %, weil der Transformationspfad ohne BEV-Gitter nicht ausführbar ist)*
- [ ] `docs/quellen.md` enthält für jede Regel eine erreichbare URL + Abrufdatum *(Register steht, Erreichbarkeit ungeprüft — siehe oben)*
- [x] `ANNAHME:`-Liste vollständig im README
- [x] Kein Personenbezug im Repo (Prüfskript vorhanden)
- [ ] Aufwandsschätzung für echte Integration, mit Bandbreite statt Punktwert *(M6; Grundlage in `PLAN.md` §10)*
