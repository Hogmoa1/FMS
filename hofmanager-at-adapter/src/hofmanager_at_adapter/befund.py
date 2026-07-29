"""Gemeinsame Sprache für Prüfergebnisse.

Import (M1) und Katasterabgleich (M2) melden dasselbe Grundmuster: eine Beobachtung mit
Gewicht, Kategorie, Betreff und Klartext. Sie teilen sich deshalb ein Vokabular, statt
jeweils ein eigenes zu erfinden — sonst müsste die spätere Oberfläche zwei Formate
darstellen und der Integrationskontrakt zwei Schemata beschreiben.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Schwere(StrEnum):
    HINWEIS = "HINWEIS"
    WARNUNG = "WARNUNG"
    FEHLER = "FEHLER"


@dataclass(frozen=True)
class Befund:
    schwere: Schwere
    kategorie: str
    betreff: str
    text: str

    def __str__(self) -> str:
        return f"[{self.schwere.value}] {self.kategorie} — {self.betreff}: {self.text}"


@dataclass(frozen=True)
class Pruefbericht:
    befunde: tuple[Befund, ...]

    def __bool__(self) -> bool:
        return bool(self.befunde)

    def mit_schwere(self, schwere: Schwere) -> tuple[Befund, ...]:
        return tuple(b for b in self.befunde if b.schwere is schwere)

    def mit_kategorie(self, kategorie: str) -> tuple[Befund, ...]:
        return tuple(b for b in self.befunde if b.kategorie == kategorie)

    @property
    def hat_fehler(self) -> bool:
        return any(b.schwere is Schwere.FEHLER for b in self.befunde)

    def zusammenfassung(self) -> str:
        zaehler = {s: len(self.mit_schwere(s)) for s in Schwere}
        return ", ".join(f"{anzahl}× {s.value}" for s, anzahl in zaehler.items() if anzahl)
