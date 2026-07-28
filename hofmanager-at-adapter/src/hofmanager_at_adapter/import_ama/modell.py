"""Domänenmodell für den eAMA-Flächenexport (Feldstücksliste).

Zwei Entwurfsentscheidungen prägen dieses Modul:

**1. Unbekannte Felder werden erhalten.** Das Exportschema ändert sich mit den
Antragsjahren (PLAN.md M1). Ein Parser, der unbekannte Elemente verwirft, verliert
genau die Information, die auf eine Schemaänderung hinweist. Jedes Modell trägt deshalb
``zusatzfelder``: alles, was der Parser nicht kennt, landet dort im Rohzustand und
übersteht einen Round-Trip.

**2. Es wird nichts interpretiert.** Codes wie ``PSMCS``, ``MS`` oder ``DIV`` und
Felder wie ``ln_anteil`` werden unverändert durchgereicht. Ihre fachliche Bedeutung ist
nicht belegt (siehe ``docs/eama-export-schema.md``), und sie zu raten wäre genau der
Fehler, den PLAN.md §5 untersagt.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

#: Namensraum des beobachteten Exports. Die Jahreszahl im Namensraum (2016) bezeichnet
#: die Schemaversion, nicht das Antragsjahr — beim MFA-2026-Export war sie unverändert.
NS_FELDSTUECKSLISTE = "http://feldstuecksliste.gsc.services.ama.at/2016/"
NS_GML = "http://www.opengis.net/gml"


class Basis(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Zusatzfeld(Basis):
    """Ein Element, das der Parser nicht kennt — unverändert aufbewahrt.

    ``pfad`` ist der lokale Elementname, ``text`` der Textinhalt (falls vorhanden),
    ``roh_xml`` die serialisierte Teilstruktur. Damit lässt sich eine Schemaänderung
    im Statusbericht benennen, ohne den Import scheitern zu lassen.
    """

    name: str
    text: str | None = None
    roh_xml: str


class MitZusatzfeldern(Basis):
    zusatzfelder: tuple[Zusatzfeld, ...] = ()

    @property
    def hat_unbekannte_felder(self) -> bool:
        return bool(self.zusatzfelder)


class Nutzungsart(Basis):
    """Code und Bezeichnung einer Nutzungsart.

    Achtung: Feldstücke und Schläge haben **getrennte** Codelisten (Buchstaben ``A``,
    ``G``, ``L``, ``S`` auf Feldstücksebene, Zahlen auf Schlagebene). Die Listen werden
    nicht zusammengeführt — siehe ``docs/glossar-de-at.md`` Zeile 7.
    """

    code: str
    bezeichnung: str


class Massnahme(Basis):
    """Eine am Schlag hängende Kennzeichnung.

    Der Export führt zwei Bauformen: die kommaseparierte Liste in ``<codes>`` und das
    strukturierte ``<begruenungsvariante>``. Beide werden hier vereinheitlicht, ohne
    ihre Bedeutung zu deuten.
    """

    herkunft: Literal["codes", "begruenungsvariante"]
    code: str
    bezeichnung: str | None = None


class Geometrie(Basis):
    """GML-Geometrie eines Feldstücks oder Schlags.

    Koordinaten bleiben im Original-CRS. Es wird **nicht** transformiert: Der
    Verwendungszweck (Anzeige, Flächenberechnung, Lenksystem) ist an dieser Stelle
    unbekannt, und PLAN.md §5 untersagt Transformationen ohne geklärten Zweck.
    """

    typ: Literal["Polygon", "Point"]
    srs_name: str
    #: Äußerer Ring als Liste von (x, y). Bei ``Point`` genau ein Koordinatenpaar.
    aussenring: tuple[tuple[float, float], ...]
    #: Innenringe (Löcher). Im beobachteten Export kommen sie auf beiden Ebenen vor.
    innenringe: tuple[tuple[tuple[float, float], ...], ...] = ()

    @property
    def ist_punkt(self) -> bool:
        return self.typ == "Point"


class Almangaben(Basis):
    """Zusatzangaben, die im Referenzexport nur an Schlägen eines Almfeldstücks auftraten.

    Die Felder werden **typisiert durchgereicht, aber nicht gedeutet**. Was ``ln_anteil``
    fachlich bewirkt, wie ``flaeche_beschirmung`` in die Futterfläche eingeht oder was
    eine Lärchenwiese förderrechtlich auslöst, ist an dieser Stelle nicht belegt — dazu
    müsste eine Quelle vorliegen (PLAN.md §5).

    Sie stehen hier und nicht in ``zusatzfelder``, weil sie beobachtet sind: Der Kanal
    für unbekannte Felder soll eine *echte* Schemaänderung melden und nicht bei jedem
    Almbetrieb hundertfach anschlagen.
    """

    #: Freitextklasse, im Referenzexport z. B. „80% bis 89,9% LN" oder „Biodiversitätsfläche".
    ln_anteil: str | None = None
    #: Kennzeichen, im Referenzexport ``J``/``N``. Nicht als bool ausgelegt — ein drittes
    #: Kennzeichen in einem Folgejahr würde sonst stillschweigend zu ``False``.
    kz_laerchenwiese: str | None = None
    flaeche_beschirmung_ha: float | None = None
    kz_keine_beschirmung: str | None = None


class Schlag(MitZusatzfeldern):
    nummer: str
    nutzungsart: Nutzungsart
    #: Punktgeometrien (z. B. Einzelbäume) tragen im beobachteten Export keine Fläche.
    flaeche_brutto_ha: float | None = None
    flaeche_netto_ha: float | None = None
    massnahmen: tuple[Massnahme, ...] = ()
    almangaben: Almangaben | None = None
    geometrie: Geometrie | None = None

    @property
    def beschirmungsabzug_ha(self) -> float | None:
        """Differenz brutto − netto. Auf Almen der Beschirmungsanteil.

        Bewusst als Differenz benannt und nicht als „Beschirmung" ausgelegt: Dass die
        Differenz stets aus der Beschirmung stammt, ist nicht belegt.
        """
        if self.flaeche_brutto_ha is None or self.flaeche_netto_ha is None:
            return None
        return round(self.flaeche_brutto_ha - self.flaeche_netto_ha, 4)


class Feldstueck(MitZusatzfeldern):
    nummer: str
    #: **Nicht** zwingend die Hauptbetriebsnummer. Almen und Gemeinschaftsweiden
    #: erscheinen im Export mit eigener Betriebsnummer.
    betriebsnummer: str
    bezeichnung: str
    nutzungsart: Nutzungsart
    flaeche_ha: float
    geometrie: Geometrie | None = None
    schlaege: tuple[Schlag, ...] = ()

    @property
    def schluessel(self) -> tuple[str, str]:
        """Der tatsächliche Primärschlüssel: Betriebsnummer **und** Feldstücksnummer.

        Die Nummer allein ist nicht eindeutig — im Referenzexport trägt sowohl ein
        Feldstück des Hauptbetriebs als auch eines der Alm die Nummer ``2``.
        """
        return (self.betriebsnummer, self.nummer)

    @property
    def summe_schlaege_brutto_ha(self) -> float:
        return round(sum(s.flaeche_brutto_ha or 0.0 for s in self.schlaege), 4)

    @property
    def summe_schlaege_netto_ha(self) -> float:
        return round(sum(s.flaeche_netto_ha or 0.0 for s in self.schlaege), 4)


class Betrieb(MitZusatzfeldern):
    """Wurzel des Exports: eine Feldstücksliste zu einer Hauptbetriebsnummer."""

    hauptbetriebsnummer: str
    bbknummer: str | None = None
    foerderart: str | None = None
    #: Zeitstempel des Exports laut ``datum``-Attribut der Wurzel.
    export_datum: str | None = None
    feldstuecke: tuple[Feldstueck, ...] = Field(default=())

    @property
    def betriebsnummern(self) -> tuple[str, ...]:
        """Alle im Export vorkommenden Betriebsnummern, Hauptbetrieb zuerst."""
        weitere = sorted(
            {fs.betriebsnummer for fs in self.feldstuecke} - {self.hauptbetriebsnummer}
        )
        return (self.hauptbetriebsnummer, *weitere)

    @property
    def summe_feldstuecke_ha(self) -> float:
        return round(sum(fs.flaeche_ha for fs in self.feldstuecke), 4)

    @property
    def anzahl_schlaege(self) -> int:
        return sum(len(fs.schlaege) for fs in self.feldstuecke)
