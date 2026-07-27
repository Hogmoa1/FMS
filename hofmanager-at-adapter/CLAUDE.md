# Arbeitsregeln für Claude Code

`PLAN.md` ist der Arbeitsauftrag. Diese Datei ist die Kurzfassung der Regeln, die bei
**jedem** Arbeitsschritt gelten — auch bei einer scheinbaren Kleinigkeit.

## Die eine Regel, die alles andere schlägt

**Rechtliche Inhalte werden nicht generiert.** Keine Frist, kein Grenzwert, keine
ÖPUL-Auflage, keine Paragrafennummer aus dem Gedächtnis. Zulässig ist ausschließlich, was
aus einer in `docs/quellen.md` registrierten Quelle stammt. Fehlt die Quelle:
`TODO-QUELLE` bzw. `UNBELEGT` eintragen und im Statusbericht melden.

Das gilt sinngemäß für URLs, Normennummern und Behördenschnittstellen: Eine URL, die nicht
belegbar aus einer Recherche stammt, wird nicht geschrieben.

## Arbeitsweise

- **Ein Meilenstein am Stück.** Nach jedem M: Statusbericht (max. 10 Zeilen), `git commit`,
  **stoppen und auf Freigabe warten**. Nicht selbstständig zum nächsten M springen.
- **Anhalten und fragen** bei den Bedingungen aus `PLAN.md` §6 — insbesondere, wenn ein
  Checkpoint fehlschlägt. Ein Checkpoint wird nicht „irgendwie grün gemacht".
- **Annahmen kennzeichnen.** Jede unvermeidliche Annahme als `ANNAHME:` kommentieren und in
  der Liste in `README.md` führen.
- **Keine Annahmen über hofmanager+.** Sprache, Datenbank, Auth, Mandantenfähigkeit sind
  unbekannt und bleiben es, bis jemand sie mitteilt.

## Daten

- In `fixtures/` liegen **ausschließlich** synthetische Daten. Keine echten
  LFBIS-Nummern, Namen, Adressen, PINs — auch nicht in Kommentaren, auch nicht „nur zum Testen".
- `python scripts/check_no_personal_data.py` läuft in der Testsuite und als pre-commit-Hook mit.
- Kein automatisiertes Einloggen oder Scrapen von eAMA/AMA-Portalen. Import ausschließlich
  aus vom Nutzer manuell exportierten Dateien.

## Geometrie

Koordinatentransformationen nur mit geklärtem Verwendungszweck. Lenksystem und
RTK-Workflow verlangen unterschiedliche Behandlung (`PLAN.md` §5 und M2). Im Zweifel fragen,
nicht annehmen.

## Abgrenzung

Kein Nachbau von Ackerschlagkartei-Funktionen: kein PSM-Live-Check, keine Düngeplanung,
keine AMA-Antragstellung (`PLAN.md` §2). Diese Felder sind in AT besetzt und binden dauerhaft
Regulatorik-Pflegeaufwand.

## Werkzeuge

```bash
pip install -e ".[dev]"       # Einrichtung
pytest                        # Tests
ruff check . && ruff format . # Lint und Format
python scripts/check_quellen.py          # Quellen-URLs prüfen (braucht Netz)
python scripts/check_no_personal_data.py # Personenbezug prüfen
```
