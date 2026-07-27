# hofmanager-at-adapter

Prototyp eines **andockbaren Österreich-Adapters** für ein bestehendes
Farm-Management-System. Zweck ist der Machbarkeitsnachweis in einem 20-Minuten-Pitch,
nicht ein Produkt. Der vollständige Arbeitsauftrag steht in [`PLAN.md`](PLAN.md).

**Stand: M0 abgeschlossen (Fundament & Glossar). M1–M6 offen.**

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
| `docs/integrationskontrakt.md` | wie ein FMS andockt | M5 |
| `rules/at/<jahr>/*.yaml` | versionierte Regeldaten, **keine Logik** | M3 |
| `src/hofmanager_at_adapter/import_ama/` | eAMA/MFA-XML → Domänenmodell | M1 |
| `src/hofmanager_at_adapter/kataster/` | BEV-Verschneidung | M2 |
| `src/hofmanager_at_adapter/compliance/` | Regel-Engine über `rules/` | M3 |
| `src/hofmanager_at_adapter/locale/` | Terminologie-Layer, liest das Glossar | M0 ✅ / M4 |
| `src/hofmanager_at_adapter/api/` | FastAPI, liefert den Integrationskontrakt | M5 |
| `scripts/check_quellen.py` | prüft alle Quellen-URLs auf Erreichbarkeit | M0 ✅ |
| `scripts/check_no_personal_data.py` | prüft das Repo auf Personenbezug | M0 ✅ |
| `fixtures/` | **nur** synthetische Daten | M1 |

## `ANNAHME:`-Liste

`PLAN.md` §5 verlangt, jede unvermeidliche Annahme sichtbar zu führen. Stand M0:

| # | Annahme | Warum sie nötig war | Wie sie aufzulösen ist |
|---|---|---|---|
| A1 | Der Adapter liegt als eigenes Unterverzeichnis `hofmanager-at-adapter/` in einem bestehenden Repository, nicht in einem leeren eigenen Repo wie in `PLAN.md` §1 vorgesehen. | Der Arbeitsbereich enthielt bereits eine Next.js-Anwendung (`fms-app/`). Ein Verzeichnis ist die kleinste Abweichung; der Adapter bleibt vollständig eigenständig und teilt keine Werkzeugkette. | Entscheidung des Auftraggebers: belassen oder in ein eigenes Repository herauslösen. Ein Herauslösen kostet nichts, solange keine Querverweise entstehen — daher entstehen keine. |
| A2 | Python-Untergrenze ist 3.11, nicht 3.12 wie in `PLAN.md` §3. | Der Entwicklungscontainer stellt 3.11.15 bereit. | Es werden keine 3.12-only-Features verwendet. Sobald 3.12 verfügbar ist, genügt eine Änderung von `requires-python`. |
| A3 | Die Module aus `PLAN.md` §3 (`import_ama`, `kataster`, `compliance`, `locale`, `api`) liegen unter einem Paket `src/hofmanager_at_adapter/` statt direkt unter `src/`. | Ein Top-Level-Paket namens `locale` würde das gleichnamige Modul der Python-Standardbibliothek beschatten und wäre nicht importierbar. Die Verzeichnisnamen aus §3 bleiben unverändert; es kommt nur eine Paketebene hinzu. | Alternative wäre eine Umbenennung des Moduls (z. B. `terminologie`), was weiter von §3 abwiche. Rückfrage bei Bedarf. |
| A4 | Für die Import-Schnittstelle wird die **LFBIS-Betriebsnummer** als Betriebs-Primärschlüssel angenommen. | Sie ist laut Statistik Austria die eindeutige bundesweite Kennung eines land-/forstwirtschaftlichen Betriebs (`docs/glossar-de-at.md` Zeile 22). | Zu bestätigen an einem echten eAMA-Export in M1. Falls der Export eine andere Kennung führt, ändert sich das Domänenmodell an genau einer Stelle. |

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

## Definition of Done (`PLAN.md` §7)

- [ ] `git clone` + ein Befehl → Demo läuft *(M6)*
- [ ] Alle Tests grün, Coverage der Kernmodule ≥ 70 % *(Tests grün; Coverage aussagekräftig ab M1)*
- [ ] `docs/quellen.md` enthält für jede Regel eine erreichbare URL + Abrufdatum *(Register steht, Erreichbarkeit ungeprüft — siehe oben)*
- [x] `ANNAHME:`-Liste vollständig im README
- [x] Kein Personenbezug im Repo (Prüfskript vorhanden)
- [ ] Aufwandsschätzung für echte Integration, mit Bandbreite statt Punktwert *(M6; Grundlage in `PLAN.md` §10)*
