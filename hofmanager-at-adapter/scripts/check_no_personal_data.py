#!/usr/bin/env python3
"""Prüft das Repo auf Personenbezug und echte Betriebsdaten (PLAN.md §5, §7).

Bewusst konservativ: lieber ein Fehlalarm, den man per Ausnahmeliste entschärft,
als eine echte LFBIS-Nummer in einem Pitch-Repo. Beendet sich mit Code 1, wenn
etwas gefunden wird.

Aufruf:  python scripts/check_no_personal_data.py [pfad]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]

# Verzeichnisse, die gar nicht erst gelesen werden.
IGNORIERTE_ORDNER = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "node_modules",
    "out",
    "htmlcov",
}

# Dateiendungen, die geprüft werden. Binärformate bleiben außen vor.
GEPRUEFTE_ENDUNGEN = {
    ".py",
    ".md",
    ".yaml",
    ".yml",
    ".json",
    ".xml",
    ".csv",
    ".txt",
    ".toml",
    ".cfg",
    ".ini",
    ".sh",
    ".geojson",
}

# Dateien, die den Prüfer selbst beschreiben und deshalb Beispielmuster enthalten dürfen.
AUSNAHMEN = {
    "scripts/check_no_personal_data.py",
    "tests/test_no_personal_data.py",
}

# Frei erfundene Betriebsnummern der Fixtures. Bewusst als geschlossene Liste geführt und
# nicht als Zahlenbereich: Jede andere siebenstellige Zahl neben dem Wort „Betriebsnummer"
# soll weiterhin anschlagen. Wer eine Fixture ergänzt, trägt die Nummer hier ein — dieser
# Eintrag ist die bewusste Erklärung „das ist erfunden", und genau die soll Arbeit machen.
SYNTHETISCHE_BETRIEBSNUMMERN = {
    "9000001",  # Hauptbetrieb der Fixtures
    "9000002",  # Alm mit eigener Betriebsnummer
    "9000099",  # fremder Betrieb, nur im Test zur Zuordnungsprüfung
}


class Muster:
    def __init__(self, name: str, regex: str, hinweis: str) -> None:
        self.name = name
        self.regex = re.compile(regex)
        self.hinweis = hinweis

    def ist_zugelassen(self, fund: str) -> bool:
        """True, wenn der Treffer nachweislich synthetisch ist."""
        if self.name != "LFBIS-Betriebsnummer":
            return False
        ziffern = re.search(r"\d{7}", fund)
        return bool(ziffern) and ziffern.group(0) in SYNTHETISCHE_BETRIEBSNUMMERN


MUSTER = [
    Muster(
        "LFBIS-Betriebsnummer",
        # Siebenstellig mit Prüfziffer (docs/glossar-de-at.md Zeile 22).
        # Nur schlagend, wenn ein einschlägiges Schlüsselwort danebensteht —
        # sonst würde jede siebenstellige Zahl anschlagen.
        r"(?i)(betriebsnummer|lfbis|bnr)\D{0,20}\b\d{7}\b",
        "Sieht nach einer echten LFBIS-Betriebsnummer aus.",
    ),
    Muster(
        "E-Mail-Adresse",
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        "E-Mail-Adressen gehören nicht ins Repo.",
    ),
    Muster(
        "PIN / Zugangscode",
        r"(?i)\b(pin|passwort|password|zugangscode|token|api[_-]?key)\b\s*[:=]\s*\S+",
        "Sieht nach einem hinterlegten Zugangsgeheimnis aus.",
    ),
    Muster(
        "österreichische Sozialversicherungsnummer",
        # 4 Ziffern laufend + 6 Ziffern Geburtsdatum, üblich mit Leerzeichen oder Schrägstrich.
        r"\b\d{4}[ /]?\d{2}\d{2}\d{2}\b(?=\D|$)",
        "Sieht nach einer Sozialversicherungsnummer aus.",
    ),
    Muster(
        "IBAN",
        r"\b[A-Z]{2}\d{2}[ ]?(?:[A-Z0-9]{4}[ ]?){2,7}[A-Z0-9]{1,4}\b",
        "IBAN gefunden.",
    ),
]


def zu_pruefende_dateien(wurzel: Path):
    for pfad in sorted(wurzel.rglob("*")):
        if not pfad.is_file():
            continue
        if any(teil in IGNORIERTE_ORDNER for teil in pfad.parts):
            continue
        if pfad.suffix.lower() not in GEPRUEFTE_ENDUNGEN:
            continue
        if pfad.relative_to(wurzel).as_posix() in AUSNAHMEN:
            continue
        yield pfad


def pruefe(wurzel: Path) -> list[str]:
    treffer: list[str] = []
    for pfad in zu_pruefende_dateien(wurzel):
        try:
            inhalt = pfad.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = pfad.relative_to(wurzel).as_posix()
        for nr, zeile in enumerate(inhalt.splitlines(), start=1):
            for muster in MUSTER:
                fund = muster.regex.search(zeile)
                if fund and not muster.ist_zugelassen(fund.group(0)):
                    treffer.append(
                        f"{rel}:{nr}: {muster.name} — {muster.hinweis} ({fund.group(0)!r})"
                    )
    return treffer


def main() -> int:
    wurzel = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else WURZEL
    treffer = pruefe(wurzel)
    if treffer:
        print("Möglicher Personenbezug gefunden (PLAN.md §5):", file=sys.stderr)
        for t in treffer:
            print(f"  {t}", file=sys.stderr)
        print(
            "\nEntweder anonymisieren oder — falls nachweislich synthetisch — "
            "in AUSNAHMEN in scripts/check_no_personal_data.py aufnehmen.",
            file=sys.stderr,
        )
        return 1
    print("Kein Personenbezug gefunden.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
