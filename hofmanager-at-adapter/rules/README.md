# `rules/` — versionierte Regeldaten

**Hier liegt keine Logik.** Nur Daten. Die Regel-Engine (M3,
`src/hofmanager_at_adapter/compliance/`) liest dieses Verzeichnis und erzeugt daraus die
datierten Termine je Betrieb.

## Warum getrennt

Regulatorik ändert sich jährlich, Code nicht. Die Trennung ist die Voraussetzung dafür, dass
das jährliche Update aus `PLAN.md` §9.1 eine Datenpflege bleibt und keine Entwicklungsaufgabe
wird — und dafür, dass ein Dritter die Pflege ohne den ursprünglichen Autor übernehmen kann
(`PLAN.md` §9.4).

## Ablage

```
rules/at/<antragsjahr>/oepul.yaml
rules/at/<antragsjahr>/konditionalitaet.yaml
rules/at/<antragsjahr>/aufzeichnungspflichten.yaml
```

Ein Antragsjahr wird nie überschrieben. Ändert sich eine Auflage unterjährig, entsteht ein
neuer Eintrag mit eigenem `gueltig_ab`, nicht eine Korrektur am alten.

## Schema je Regel (`PLAN.md` M3)

| Feld | Pflicht | Bedeutung |
|---|---|---|
| `id` | ja | stabil über Jahre hinweg, damit Termine wiedererkennbar bleiben |
| `titel` | ja | Anzeigetext |
| `gilt_fuer` | ja | Maßnahme oder Nutzung, an die die Regel gebunden ist |
| `frist` | ja | Datum oder Datumsregel |
| `quelle_url` | **ja** | ohne dieses Feld wird die Regel **abgelehnt** — harter Fehler, kein Warning |
| `quelle_stand` | ja | Stand-Datum des zitierten Dokuments |
| `gueltig_ab` | ja | ab wann die Regel greift |
| `gueltig_bis` | ja | bis wann; leer = offen |
| `unsicherheit` | ja | was an dieser Regel unklar ist; leer ist erlaubt, Fehlen nicht |

Jede `quelle_url` muss zu einem Eintrag in `docs/quellen.md` gehören.

## Stand

Leer. Regeldateien entstehen in M3 — **erst nach** der Quellenrecherche, nicht davor.
`PLAN.md` §10.1 veranschlagt für M3 25–45 Stunden reine Recherche ohne Code; dieser Anteil
wird nicht durch Vorwegnahme eingespart.
