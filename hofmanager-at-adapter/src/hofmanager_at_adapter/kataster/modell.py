"""Domänenmodell der Katasterbrücke: Grundstücksbezug je Schlag.

Die Datenquelle ist die **Feldstücksliste mit Grundstücken** aus eAMA — ein PDF, das je
Schlag die beteiligten Grundstücke mit Katastralgemeinde, Rechtsverhältnis und Teilfläche
ausweist.

Das ist etwas anderes als eine geometrische Verschneidung: Es ist die von der AMA geführte
**Zuordnung**, nicht deren Nachrechnung. Beides hat seinen Wert — die Zuordnung sagt, was
gilt; eine Verschneidung mit BEV-Daten sagt, ob es geometrisch aufgeht. Der Adapter
liefert zunächst die Zuordnung und den Flächenabgleich gegen den XML-Export; die
geometrische Verschneidung folgt, sobald DKM-Daten vorliegen.

**Rechtsverhältniscodes werden nicht gedeutet.** Im Referenzdokument kamen ``E``, ``P``
und ``N`` vor. Eine Quelle, die diese Codes definiert, wurde nicht gefunden (siehe
``docs/kataster-quelle-schema.md``). Sie werden als Rohcode geführt. Aus einem geratenen
``P = Pacht`` würde sonst am Ende eine Pachtquote im Pitch — eine Zahl, die niemand
belegen kann.
"""

from __future__ import annotations

from collections import Counter

from pydantic import BaseModel, ConfigDict

#: Platzhalter, den das Referenzdokument für einen fehlenden Katasterbezug setzt.
UNBESTIMMT = "?"


class Basis(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Katasterbezug(Basis):
    """Eine Zeile: Anteil eines Grundstücks an einem Schlag."""

    #: Katastralgemeindenummer, oder ``"?"`` wenn im Dokument nicht bestimmt.
    kg: str
    #: Grundstücksnummer, oder ``"?"``. Kann Bruchform tragen (``234/1``).
    grundstueck: str
    #: Rohcode, im Referenzdokument ``E``, ``P`` oder ``N``. ``None``, wenn die Zeile
    #: gar kein Rechtsverhältnis nennt — das kam vor und ist kein Fehler.
    rechtsverhaeltnis: str | None = None
    flaeche_ha: float

    @property
    def ist_unbestimmt(self) -> bool:
        """True, wenn die Fläche keinem Grundstück zugeordnet ist.

        Diese Zeilen sind der interessanteste Teil des Dokuments: Fläche, die beantragt
        ist, aber im Kataster nicht verortet. Sie werden nie stillschweigend verworfen.
        """
        return self.kg == UNBESTIMMT or self.grundstueck == UNBESTIMMT

    @property
    def schluessel(self) -> tuple[str, str]:
        return (self.kg, self.grundstueck)


class SchlagBezug(Basis):
    """Alle Grundstücksanteile eines Schlags."""

    betriebsnummer: str
    feldstueck_nummer: str
    schlag_nummer: str
    #: Erste Zeile des Schlageintrags, unverändert. Enthält Nutzung, Fläche und ggf.
    #: Almangaben — hier bewusst nicht zerlegt, weil der XML-Export dafür die
    #: verlässlichere Quelle ist.
    beschreibung: str
    schlag_flaeche_ha: float | None = None
    bezuege: tuple[Katasterbezug, ...] = ()

    @property
    def schluessel(self) -> tuple[str, str, str]:
        return (self.betriebsnummer, self.feldstueck_nummer, self.schlag_nummer)

    @property
    def summe_kataster_ha(self) -> float:
        return round(sum(b.flaeche_ha for b in self.bezuege), 4)

    @property
    def summe_unbestimmt_ha(self) -> float:
        return round(sum(b.flaeche_ha for b in self.bezuege if b.ist_unbestimmt), 4)

    def anteile_nach_rechtsverhaeltnis(self) -> dict[str | None, float]:
        """Hektar je Rechtsverhältnis-Rohcode. ``None`` = Zeile ohne Angabe."""
        anteile: dict[str | None, float] = {}
        for bezug in self.bezuege:
            anteile[bezug.rechtsverhaeltnis] = round(
                anteile.get(bezug.rechtsverhaeltnis, 0.0) + bezug.flaeche_ha, 4
            )
        return anteile


class Grundstuecksliste(Basis):
    """Das gesamte Dokument."""

    betriebsnummer: str
    #: Kopfzeile des Dokuments, z. B. Datenbasis und Erstellungszeitpunkt. Wird
    #: mitgeführt, weil sie den **Stand** benennt — der vom XML-Export abweichen kann.
    kopfzeile: str | None = None
    schlaege: tuple[SchlagBezug, ...] = ()
    #: Summe laut Fußzeile des Dokuments, falls vorhanden.
    ausgewiesene_summe_ha: float | None = None

    @property
    def summe_kataster_ha(self) -> float:
        return round(sum(s.summe_kataster_ha for s in self.schlaege), 4)

    @property
    def summe_unbestimmt_ha(self) -> float:
        return round(sum(s.summe_unbestimmt_ha for s in self.schlaege), 4)

    @property
    def betriebsnummern(self) -> tuple[str, ...]:
        weitere = sorted({s.betriebsnummer for s in self.schlaege} - {self.betriebsnummer})
        return (self.betriebsnummer, *weitere)

    @property
    def katastralgemeinden(self) -> tuple[str, ...]:
        return tuple(
            sorted(
                {b.kg for s in self.schlaege for b in s.bezuege if b.kg != UNBESTIMMT},
                key=lambda k: (len(k), k),
            )
        )

    def grundstuecke(self) -> tuple[tuple[str, str], ...]:
        """Alle vorkommenden Grundstücke als ``(kg, nummer)``, ohne unbestimmte."""
        return tuple(
            sorted({b.schluessel for s in self.schlaege for b in s.bezuege if not b.ist_unbestimmt})
        )

    def anteile_nach_rechtsverhaeltnis(self) -> dict[str | None, float]:
        gesamt: Counter[str | None] = Counter()
        for schlag in self.schlaege:
            for code, flaeche in schlag.anteile_nach_rechtsverhaeltnis().items():
                gesamt[code] += flaeche
        return {code: round(flaeche, 4) for code, flaeche in gesamt.items()}
