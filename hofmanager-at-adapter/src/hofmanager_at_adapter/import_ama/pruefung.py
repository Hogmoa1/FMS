"""Prüfung eines eingelesenen Exports: Flächensummen, Geometrie, Duplikate.

**Diese Modul repariert nichts.** Es berichtet. Eine Abweichung zwischen der
Feldstücksfläche und der Summe ihrer Schläge ist eine Aussage über die Daten — wer sie
stillschweigend glättet, verliert genau das Signal, wegen dessen dieser Adapter gebaut
wird (PLAN.md M2-Checkpoint, sinngemäß auch für M1).

Die Schwellen sind Voreinstellungen, keine fachlichen Grenzwerte. Sie stammen aus keiner
Rechtsquelle und behaupten auch nicht, welche Abweichung förderrechtlich zulässig ist.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from shapely.errors import GEOSException
from shapely.geometry import Polygon
from shapely.validation import explain_validity

from hofmanager_at_adapter.import_ama.modell import Betrieb, Feldstueck, Geometrie, Schlag

#: Relative Abweichung, ab der eine Flächendifferenz berichtet wird.
TOLERANZ_RELATIV = 0.001
#: Absolute Untergrenze in Hektar. Verhindert, dass Rundungsreste bei Kleinstflächen
#: als Befund erscheinen.
TOLERANZ_ABSOLUT_HA = 0.0005
#: Mindestanzahl Stützpunkte eines geschlossenen Rings.
MIN_RINGPUNKTE = 4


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

    @property
    def hat_fehler(self) -> bool:
        return any(b.schwere is Schwere.FEHLER for b in self.befunde)

    def zusammenfassung(self) -> str:
        zaehler = {s: len(self.mit_schwere(s)) for s in Schwere}
        return ", ".join(f"{anzahl}× {s.value}" for s, anzahl in zaehler.items() if anzahl)


def _weicht_ab(ist: float, soll: float) -> bool:
    differenz = abs(ist - soll)
    if differenz <= TOLERANZ_ABSOLUT_HA:
        return False
    bezug = max(abs(soll), TOLERANZ_ABSOLUT_HA)
    return differenz / bezug > TOLERANZ_RELATIV


def _als_polygon(geometrie: Geometrie) -> Polygon:
    return Polygon(geometrie.aussenring, geometrie.innenringe)


def _pruefe_geometrie(geometrie: Geometrie | None, betreff: str) -> list[Befund]:
    if geometrie is None:
        return [
            Befund(
                Schwere.HINWEIS,
                "Geometrie",
                betreff,
                "keine Geometrie im Export enthalten",
            )
        ]

    if geometrie.ist_punkt:
        return []

    befunde: list[Befund] = []
    ringe = [("Außenring", geometrie.aussenring)]
    ringe += [(f"Innenring {i + 1}", ring) for i, ring in enumerate(geometrie.innenringe)]

    for name, ring in ringe:
        if len(ring) < MIN_RINGPUNKTE:
            befunde.append(
                Befund(
                    Schwere.FEHLER,
                    "Geometrie",
                    betreff,
                    f"{name} hat nur {len(ring)} Stützpunkte, mindestens {MIN_RINGPUNKTE} nötig",
                )
            )
        elif ring[0] != ring[-1]:
            befunde.append(
                Befund(
                    Schwere.FEHLER,
                    "Geometrie",
                    betreff,
                    f"{name} ist nicht geschlossen: beginnt bei {ring[0]}, endet bei {ring[-1]}",
                )
            )

    if befunde:
        return befunde

    try:
        polygon = _als_polygon(geometrie)
        if not polygon.is_valid:
            befunde.append(
                Befund(
                    Schwere.FEHLER,
                    "Geometrie",
                    betreff,
                    f"ungültige Geometrie: {explain_validity(polygon)}",
                )
            )
        elif polygon.is_empty:
            befunde.append(Befund(Schwere.FEHLER, "Geometrie", betreff, "leere Geometrie"))
    except (GEOSException, ValueError) as fehler:
        befunde.append(Befund(Schwere.FEHLER, "Geometrie", betreff, f"nicht auswertbar: {fehler}"))

    return befunde


def _pruefe_schlag(schlag: Schlag, betreff: str) -> list[Befund]:
    befunde = _pruefe_geometrie(schlag.geometrie, betreff)

    brutto, netto = schlag.flaeche_brutto_ha, schlag.flaeche_netto_ha

    if brutto is None and netto is None:
        schwere = (
            Schwere.HINWEIS
            if schlag.geometrie is not None and schlag.geometrie.ist_punkt
            else Schwere.WARNUNG
        )
        befunde.append(
            Befund(
                schwere,
                "Fläche",
                betreff,
                "keine Flächenangabe"
                + (
                    " (Punktgeometrie — im Referenzexport der Normalfall)"
                    if schwere is Schwere.HINWEIS
                    else ""
                ),
            )
        )
    elif brutto is not None and netto is not None and netto > brutto + TOLERANZ_ABSOLUT_HA:
        befunde.append(
            Befund(
                Schwere.FEHLER,
                "Fläche",
                betreff,
                f"Nettofläche {netto:.4f} ha übersteigt Bruttofläche {brutto:.4f} ha",
            )
        )

    if schlag.hat_unbekannte_felder:
        namen = ", ".join(z.name for z in schlag.zusatzfelder)
        befunde.append(
            Befund(
                Schwere.HINWEIS,
                "Schema",
                betreff,
                f"unbekannte Elemente erhalten, nicht verworfen: {namen}",
            )
        )

    return befunde


def _pruefe_feldstueck(feldstueck: Feldstueck) -> list[Befund]:
    betreff = f"Feldstück {feldstueck.betriebsnummer}/{feldstueck.nummer}"
    befunde = _pruefe_geometrie(feldstueck.geometrie, betreff)

    summe = feldstueck.summe_schlaege_brutto_ha
    if feldstueck.schlaege and _weicht_ab(summe, feldstueck.flaeche_ha):
        differenz = summe - feldstueck.flaeche_ha
        prozent = differenz / feldstueck.flaeche_ha * 100 if feldstueck.flaeche_ha else float("inf")
        befunde.append(
            Befund(
                Schwere.WARNUNG,
                "Flächensumme",
                betreff,
                f"Summe der Schläge (brutto) {summe:.4f} ha weicht von der Feldstücksfläche "
                f"{feldstueck.flaeche_ha:.4f} ha ab: {differenz:+.4f} ha ({prozent:+.2f} %)",
            )
        )

    if not feldstueck.schlaege:
        befunde.append(Befund(Schwere.WARNUNG, "Struktur", betreff, "Feldstück ohne Schläge"))

    schlagnummern: dict[str, int] = {}
    for schlag in feldstueck.schlaege:
        schlagnummern[schlag.nummer] = schlagnummern.get(schlag.nummer, 0) + 1
        befunde.extend(_pruefe_schlag(schlag, f"{betreff}, Schlag {schlag.nummer}"))

    for nummer, anzahl in schlagnummern.items():
        if anzahl > 1:
            befunde.append(
                Befund(
                    Schwere.FEHLER,
                    "Duplikat",
                    betreff,
                    f"Schlagnummer {nummer} kommt {anzahl}× vor",
                )
            )

    if feldstueck.hat_unbekannte_felder:
        namen = ", ".join(z.name for z in feldstueck.zusatzfelder)
        befunde.append(
            Befund(
                Schwere.HINWEIS,
                "Schema",
                betreff,
                f"unbekannte Elemente erhalten, nicht verworfen: {namen}",
            )
        )

    return befunde


def pruefe(betrieb: Betrieb) -> Pruefbericht:
    """Prüft einen eingelesenen Export und gibt alle Befunde zurück."""
    befunde: list[Befund] = []
    betreff_betrieb = f"Betrieb {betrieb.hauptbetriebsnummer}"

    if not betrieb.feldstuecke:
        befunde.append(
            Befund(Schwere.WARNUNG, "Struktur", betreff_betrieb, "Export enthält kein Feldstück")
        )

    schluessel: dict[tuple[str, str], int] = {}
    for feldstueck in betrieb.feldstuecke:
        schluessel[feldstueck.schluessel] = schluessel.get(feldstueck.schluessel, 0) + 1
        befunde.extend(_pruefe_feldstueck(feldstueck))

    for (betriebsnummer, nummer), anzahl in schluessel.items():
        if anzahl > 1:
            befunde.append(
                Befund(
                    Schwere.FEHLER,
                    "Duplikat",
                    betreff_betrieb,
                    f"Feldstück {betriebsnummer}/{nummer} kommt {anzahl}× vor",
                )
            )

    fremde = list(betrieb.betriebsnummern[1:])
    if fremde:
        befunde.append(
            Befund(
                Schwere.HINWEIS,
                "Struktur",
                betreff_betrieb,
                "Export enthält Feldstücke weiterer Betriebsnummern "
                f"({', '.join(fremde)}) — Feldstücksnummern sind nur je Betriebsnummer eindeutig",
            )
        )

    srs = {
        geometrie.srs_name
        for feldstueck in betrieb.feldstuecke
        for geometrie in _alle_geometrien(feldstueck)
        if geometrie.srs_name
    }
    if len(srs) > 1:
        befunde.append(
            Befund(
                Schwere.WARNUNG,
                "Geometrie",
                betreff_betrieb,
                f"gemischte Koordinatensysteme im Export: {sorted(srs)}",
            )
        )

    if betrieb.hat_unbekannte_felder:
        namen = ", ".join(z.name for z in betrieb.zusatzfelder)
        befunde.append(
            Befund(
                Schwere.HINWEIS,
                "Schema",
                betreff_betrieb,
                f"unbekannte Elemente erhalten, nicht verworfen: {namen}",
            )
        )

    return Pruefbericht(tuple(befunde))


def _alle_geometrien(feldstueck: Feldstueck):
    if feldstueck.geometrie is not None:
        yield feldstueck.geometrie
    for schlag in feldstueck.schlaege:
        if schlag.geometrie is not None:
            yield schlag.geometrie
