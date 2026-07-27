"""Liest das Glossar aus ``docs/glossar-de-at.md`` und das Quellenregister aus
``docs/quellen.md``.

Das Markdown ist die Quelle der Wahrheit — nicht ein daneben liegender Datenexport.
Begründung: Das Glossar muss von Fachleuten ohne Werkzeugkette gepflegt werden können
(PLAN.md §9.4: „so gebaut, dass ein Dritter sie ohne mich weiterführen kann").
Der Preis dafür ist dieser Parser plus die Tests, die die Tabellenstruktur festnageln.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

#: Marker für eine bewusst offen gelassene Stelle (PLAN.md §5).
UNBELEGT = "UNBELEGT"

#: Quellen-IDs sehen so aus: Q-AMA-MFA-2026
_QUELLEN_ID = re.compile(r"\bQ-[A-Z0-9]+(?:-[A-Z0-9]+)*\b")

_PROJEKT_WURZEL = Path(__file__).resolve().parents[3]
GLOSSAR_PFAD = _PROJEKT_WURZEL / "docs" / "glossar-de-at.md"
QUELLEN_PFAD = _PROJEKT_WURZEL / "docs" / "quellen.md"


@dataclass(frozen=True)
class Begriffspaar:
    """Eine Zeile der Glossartabelle."""

    nummer: int
    de_de: str
    de_at: str
    erlaeuterung: str
    quellen: tuple[str, ...] = field(default_factory=tuple)

    @property
    def de_unbelegt(self) -> bool:
        return UNBELEGT in self.de_de

    @property
    def at_unbelegt(self) -> bool:
        return UNBELEGT in self.de_at


@dataclass(frozen=True)
class Quelle:
    """Ein Eintrag des Quellenregisters."""

    id: str
    titel: str
    url: str
    gefunden_am: str
    status: str

    @property
    def gelesen(self) -> bool:
        """True nur, wenn das Dokument tatsächlich geöffnet wurde.

        Regeldateien in ``rules/`` dürfen sich ab M3 nur auf ``GELESEN``-Quellen stützen.
        """
        return self.status == "GELESEN"


def _tabellenzeilen(text: str) -> list[list[str]]:
    """Alle Markdown-Tabellenzeilen als Zellenlisten, ohne Kopf- und Trennzeilen."""
    zeilen: list[list[str]] = []
    for rohzeile in text.splitlines():
        zeile = rohzeile.strip()
        if not zeile.startswith("|") or not zeile.endswith("|"):
            continue
        zellen = [z.strip() for z in zeile.strip("|").split("|")]
        if all(set(z) <= {"-", ":"} and z for z in zellen):  # Trennzeile
            continue
        zeilen.append(zellen)
    return zeilen


def _entkleiden(zelle: str) -> str:
    """Backticks und Fettdruck entfernen, damit Vergleiche auf Klartext laufen."""
    return zelle.replace("`", "").replace("**", "").strip()


def lade_begriffspaare(pfad: Path | None = None) -> list[Begriffspaar]:
    """Liest die Glossartabelle. Zeilen ohne führende Nummer werden übergangen —
    so stören zusätzliche Tabellen im Dokument (z. B. die Lesehilfe) nicht."""
    text = (pfad or GLOSSAR_PFAD).read_text(encoding="utf-8")
    paare: list[Begriffspaar] = []
    for zellen in _tabellenzeilen(text):
        if len(zellen) != 5 or not zellen[0].isdigit():
            continue
        paare.append(
            Begriffspaar(
                nummer=int(zellen[0]),
                de_de=_entkleiden(zellen[1]),
                de_at=_entkleiden(zellen[2]),
                erlaeuterung=zellen[3].strip(),
                quellen=tuple(_QUELLEN_ID.findall(zellen[4])),
            )
        )
    return paare


def lade_quellen(pfad: Path | None = None) -> dict[str, Quelle]:
    """Liest das Quellenregister als Abbildung ID → Quelle."""
    text = (pfad or QUELLEN_PFAD).read_text(encoding="utf-8")
    quellen: dict[str, Quelle] = {}
    for zellen in _tabellenzeilen(text):
        if len(zellen) != 5:
            continue
        quell_id = _entkleiden(zellen[0])
        if not _QUELLEN_ID.fullmatch(quell_id):
            continue
        quellen[quell_id] = Quelle(
            id=quell_id,
            titel=zellen[1].strip(),
            url=zellen[2].strip(),
            gefunden_am=zellen[3].strip(),
            status=_entkleiden(zellen[4]),
        )
    return quellen
