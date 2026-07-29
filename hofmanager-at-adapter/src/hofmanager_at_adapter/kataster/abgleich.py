"""Abgleich XML-Flächenexport × Feldstücksliste mit Grundstücken.

Das ist der Kern der Katasterbrücke, soweit er **ohne** BEV-Geometrien möglich ist: Zwei
unabhängig erzeugte eAMA-Dokumente beschreiben dieselben Schläge, das eine mit Geometrie
und Fläche, das andere mit Grundstücksbezug und Fläche. Wo sie auseinanderlaufen, steht
eine Frage im Raum, die ein Betriebsleiter beantworten können sollte.

Was hier **nicht** passiert:

* Keine geometrische Verschneidung. Dafür fehlen die BEV-Grundstücksgeometrien; siehe
  ``docs/kataster-quelle-schema.md``.
* Keine Deutung der Rechtsverhältniscodes. ``E``, ``P`` und ``N`` werden gezählt und
  ausgewiesen, nicht übersetzt. Eine Eigentums-/Pachtquote entsteht erst, wenn die Codes
  belegt sind.
* Keine Korrektur. Abweichungen werden gelistet, nicht geglättet.
"""

from __future__ import annotations

from dataclasses import dataclass

from hofmanager_at_adapter.befund import Befund, Pruefbericht, Schwere
from hofmanager_at_adapter.import_ama.modell import Betrieb, Schlag
from hofmanager_at_adapter.kataster.modell import UNBESTIMMT, Grundstuecksliste, SchlagBezug

#: Ab dieser relativen Abweichung wird ein Schlag gelistet (PLAN.md M2-Checkpoint).
SCHWELLE_PROZENT = 5.0
#: Darunter gilt eine Differenz als Rundungsrest des Dokuments, das auf vier
#: Nachkommastellen abschneidet.
TOLERANZ_ABSOLUT_HA = 0.0005


@dataclass(frozen=True)
class Schlagabweichung:
    """Flächenvergleich für einen Schlag, der in beiden Dokumenten vorkommt."""

    schluessel: tuple[str, str, str]
    mfa_brutto_ha: float | None
    kataster_ha: float
    unbestimmt_ha: float

    @property
    def differenz_ha(self) -> float | None:
        if self.mfa_brutto_ha is None:
            return None
        return round(self.kataster_ha - self.mfa_brutto_ha, 4)

    @property
    def prozent(self) -> float | None:
        if self.mfa_brutto_ha in (None, 0.0) or self.differenz_ha is None:
            return None
        return round(self.differenz_ha / self.mfa_brutto_ha * 100, 2)

    @property
    def ueber_schwelle(self) -> bool:
        return self.prozent is not None and abs(self.prozent) > SCHWELLE_PROZENT


@dataclass(frozen=True)
class Abgleichbericht:
    abweichungen: tuple[Schlagabweichung, ...]
    befunde: tuple[Befund, ...]
    #: Hektar je Rechtsverhältnis-Rohcode über den ganzen Betrieb.
    anteile_nach_rechtsverhaeltnis: dict[str | None, float]

    @property
    def bericht(self) -> Pruefbericht:
        return Pruefbericht(self.befunde)

    @property
    def ueber_schwelle(self) -> tuple[Schlagabweichung, ...]:
        """Die Fälle, die PLAN.md M2 ausdrücklich gelistet sehen will."""
        return tuple(a for a in self.abweichungen if a.ueber_schwelle)

    def zusammenfassung(self) -> str:
        return (
            f"{len(self.abweichungen)} Schläge verglichen, "
            f"{len(self.ueber_schwelle)} über {SCHWELLE_PROZENT:.0f} % Abweichung; "
            f"{self.bericht.zusammenfassung() or 'keine Befunde'}"
        )


def _mfa_schlaege(betrieb: Betrieb) -> dict[tuple[str, str, str], Schlag]:
    return {
        (feldstueck.betriebsnummer, feldstueck.nummer, schlag.nummer): schlag
        for feldstueck in betrieb.feldstuecke
        for schlag in feldstueck.schlaege
    }


def _kataster_schlaege(liste: Grundstuecksliste) -> dict[tuple[str, str, str], SchlagBezug]:
    return {schlag.schluessel: schlag for schlag in liste.schlaege}


def _stand_vergleichen(betrieb: Betrieb, liste: Grundstuecksliste) -> list[Befund]:
    """Warnt, wenn die beiden Dokumente nicht denselben Stand haben.

    Die Feldstücksliste trägt ihren Erstellungszeitpunkt in der Kopfzeile, der XML-Export
    im ``datum``-Attribut. Stammen sie aus verschiedenen Bearbeitungsständen, ist jede
    Abweichung zwischen ihnen zunächst ein Zeitversatz und kein Datenfehler — diese
    Unterscheidung muss sichtbar sein, bevor jemand anfängt, Flächen zu suchen.
    """
    if not liste.kopfzeile or not betrieb.export_datum:
        return []

    xml_tag = betrieb.export_datum[:10]  # ISO: YYYY-MM-DD
    import re

    treffer = re.search(r"am (\d{2})\.(\d{2})\.(\d{4})", liste.kopfzeile)
    if not treffer:
        return []
    pdf_tag = f"{treffer.group(3)}-{treffer.group(2)}-{treffer.group(1)}"
    if pdf_tag == xml_tag:
        return []

    schwere = Schwere.WARNUNG
    text = (
        f"XML-Export vom {xml_tag}, Grundstücksliste vom {pdf_tag}. "
        "Abweichungen zwischen beiden können ein Zeitversatz sein, kein Datenfehler."
    )
    if "IN BEARBEITUNG" in liste.kopfzeile:
        text += " Die Grundstücksliste ist zudem als 'IN BEARBEITUNG' gekennzeichnet."
    return [Befund(schwere, "Stand", f"Betrieb {betrieb.hauptbetriebsnummer}", text)]


def vergleiche(betrieb: Betrieb, liste: Grundstuecksliste) -> Abgleichbericht:
    """Stellt beide Dokumente gegenüber."""
    mfa = _mfa_schlaege(betrieb)
    kataster = _kataster_schlaege(liste)
    befunde: list[Befund] = list(_stand_vergleichen(betrieb, liste))
    betreff_betrieb = f"Betrieb {betrieb.hauptbetriebsnummer}"

    if betrieb.hauptbetriebsnummer != liste.betriebsnummer:
        befunde.append(
            Befund(
                Schwere.FEHLER,
                "Zuordnung",
                betreff_betrieb,
                f"Die Dokumente gehören zu verschiedenen Betrieben: XML "
                f"{betrieb.hauptbetriebsnummer}, Grundstücksliste {liste.betriebsnummer}",
            )
        )
        return Abgleichbericht((), tuple(befunde), {})

    abweichungen: list[Schlagabweichung] = []
    for schluessel in sorted(set(mfa) & set(kataster)):
        bezug = kataster[schluessel]
        abweichung = Schlagabweichung(
            schluessel=schluessel,
            mfa_brutto_ha=mfa[schluessel].flaeche_brutto_ha,
            kataster_ha=bezug.summe_kataster_ha,
            unbestimmt_ha=bezug.summe_unbestimmt_ha,
        )
        abweichungen.append(abweichung)

        betreff = f"Feldstück {schluessel[0]}/{schluessel[1]}, Schlag {schluessel[2]}"
        if abweichung.ueber_schwelle:
            befunde.append(
                Befund(
                    Schwere.WARNUNG,
                    "Katasterabweichung",
                    betreff,
                    f"Grundstückssumme {abweichung.kataster_ha:.4f} ha gegen MFA-Bruttofläche "
                    f"{abweichung.mfa_brutto_ha:.4f} ha: {abweichung.differenz_ha:+.4f} ha "
                    f"({abweichung.prozent:+.2f} %)",
                )
            )
        if abweichung.unbestimmt_ha > TOLERANZ_ABSOLUT_HA:
            befunde.append(
                Befund(
                    Schwere.WARNUNG,
                    "Restfläche",
                    betreff,
                    f"{abweichung.unbestimmt_ha:.4f} ha ohne Katasterbezug "
                    f"('{UNBESTIMMT}' in der Grundstücksliste)",
                )
            )

    for schluessel in sorted(set(mfa) - set(kataster)):
        befunde.append(
            Befund(
                Schwere.HINWEIS,
                "Zuordnung",
                f"Feldstück {schluessel[0]}/{schluessel[1]}, Schlag {schluessel[2]}",
                "im XML-Export vorhanden, in der Grundstücksliste nicht zuzuordnen",
            )
        )

    for schluessel in sorted(set(kataster) - set(mfa)):
        ohne_nummer = schluessel[2] == UNBESTIMMT
        befunde.append(
            Befund(
                Schwere.HINWEIS if ohne_nummer else Schwere.WARNUNG,
                "Zuordnung",
                f"Feldstück {schluessel[0]}/{schluessel[1]}, Schlag {schluessel[2]}",
                (
                    "Schlagnummer im PDF-Text nicht lesbar (Seitenumbruch) — nicht aus der "
                    "Reihenfolge erraten; Zuordnung ist von Hand zu bestätigen"
                    if ohne_nummer
                    else "in der Grundstücksliste vorhanden, im XML-Export nicht zuzuordnen"
                ),
            )
        )

    unbestimmt = liste.summe_unbestimmt_ha
    if unbestimmt > TOLERANZ_ABSOLUT_HA:
        befunde.append(
            Befund(
                Schwere.HINWEIS,
                "Restfläche",
                betreff_betrieb,
                f"insgesamt {unbestimmt:.4f} ha ohne Katasterbezug",
            )
        )

    anteile = liste.anteile_nach_rechtsverhaeltnis()
    if anteile:
        befunde.append(
            Befund(
                Schwere.HINWEIS,
                "Rechtsverhältnis",
                betreff_betrieb,
                "Rohcodes ohne Deutung: "
                + ", ".join(
                    f"{code or 'ohne Angabe'} = {flaeche:.4f} ha"
                    for code, flaeche in sorted(anteile.items(), key=lambda p: -p[1])
                )
                + ". Die Bedeutung der Codes ist unbelegt — daraus folgt noch keine Pachtquote.",
            )
        )

    return Abgleichbericht(tuple(abweichungen), tuple(befunde), anteile)
