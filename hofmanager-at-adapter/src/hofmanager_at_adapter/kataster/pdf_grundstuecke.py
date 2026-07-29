"""Parser für die eAMA-„Feldstücksliste mit Grundstücken" (PDF).

Das Dokument ist ein Druckerzeugnis, kein Datenformat. Der Parser arbeitet deshalb auf
dem extrahierten Text und ist an drei Stellen bewusst misstrauisch:

**1. Zeilenumbrüche.** Ein Schlageintrag kann über zwei Zeilen laufen
(``… VARIANTE`` / ``6 ÖPUL 0,6477 PSMCS``). Die Fortsetzungszeile beginnt mit einer
Zahl und sähe wie ein neuer Schlag aus. Ein Eintrag gilt daher erst als vollständig,
wenn er auf eine Fläche (optional gefolgt von Codes) endet — vorher wird weitergelesen.
Ohne diese Regel entstehen Phantomschläge mit fremden Flächen.

**2. Seitenumbrüche.** Kopf- und Fußzeilen stehen mitten zwischen den Datenzeilen und
werden vor der Auswertung entfernt.

**3. Fehlender Katasterbezug.** Zeilen der Form ``KG ?, Grundstück ?`` kommen vor. Sie
werden übernommen und als unbestimmt markiert, nicht übersprungen.

Der Parser deutet **keine** Codes — weder Rechtsverhältnisse noch Nutzungscodes.
"""

from __future__ import annotations

import re
from pathlib import Path

from hofmanager_at_adapter.kataster.modell import (
    UNBESTIMMT,
    Grundstuecksliste,
    Katasterbezug,
    SchlagBezug,
)


class KatasterImportFehler(Exception):
    """Das Dokument ist so nicht auswertbar."""


# Ende eines Schlageintrags: eine Fläche (optional gefolgt von Codes wie ``MS,PSMCS``)
# **oder** die Strichfolge, mit der das Dokument eine fehlende Fläche darstellt. Letztere
# trat im Referenzdokument genau bei den Schlägen auf, die im XML-Export eine
# Punktgeometrie tragen und dort ebenfalls keine Fläche haben.
_ENDET_MIT_FLAECHE = re.compile(r"(?:\d+,\d{4}(?: [A-ZÄÖÜ][A-ZÄÖÜ,]*)?|-{3,})$")

# ``2167832 1 HAUSACKER 7,3563 A 1 GLÖZ HECKE / UFERGEHÖLZ 0,1169``
_FELDSTUECK = re.compile(
    r"^(?P<betriebsnummer>\d{6,8}) (?P<fsnr>\d+) (?P<bezeichnung>.+?) "
    r"(?P<flaeche>\d+,\d{4}) (?P<nutzungsart>[A-Z]) (?P<schlagnr>\d+) (?P<rest>.*)$"
)

# ``2 GRÜNBRACHE 0,0222 DIV``
_SCHLAG = re.compile(r"^(?P<schlagnr>\d+) (?P<rest>\D.*)$")

# ``KG 51018, Grundstück 234/1, Rechtsverhältnis E 0,05 05``
# Die Fläche ist im PDF-Text durch die Spaltensetzung zerteilt (``0,05 05``).
_GRUNDSTUECK = re.compile(
    r"^KG (?P<kg>\S+?), Grundstück (?P<gst>\S+?)"
    r"(?:, Rechtsverhältnis (?P<rv>\w+))? (?P<flaeche>[\d,][\d, ]*)$"
)

_SUMME = re.compile(r"\*\*\* SUMME ALLER SCHLÄGE \*\*\*\s*(?P<flaeche>\d+,\d{4})")

# Kopf-, Fuß- und Layoutzeilen des Druckstücks.
_RAUSCHEN_EXAKT = {
    "X",
    "<>",
    "* *",
    "Betriebs-",
    "stättennr.",
    "Feldstück Schlag",
    "Nr. Bezeichnung Fläche",
    "in ha",
    "Nutz.",
    "art Nr. Nutzung / Sorte / Begrünungsvariante Fläche",
    "in ha Codes",
}
_RAUSCHEN_MUSTER = (
    re.compile(r"^<Plex:"),
    re.compile(r"^<Kuvertinfo:"),
    re.compile(r"^Erstellt mit Datenbasis"),
    re.compile(r"Seite: \d+ von \d+$"),
    re.compile(r"^Die Fläche wird nach der vierten Nachkommastelle abgeschnitten"),
)


def _ist_rauschen(zeile: str) -> bool:
    if zeile in _RAUSCHEN_EXAKT:
        return True
    return any(muster.search(zeile) for muster in _RAUSCHEN_MUSTER)


def _flaeche(rohwert: str) -> float:
    """``"0,05 05"`` → ``0.0505``. Die Leerzeichen stammen aus der Spaltensetzung."""
    bereinigt = rohwert.replace(" ", "").replace(",", ".")
    try:
        return float(bereinigt)
    except ValueError as fehler:
        raise KatasterImportFehler(f"Fläche nicht lesbar: {rohwert!r}") from fehler


def _flaeche_aus_beschreibung(beschreibung: str) -> float | None:
    """Letzte Fläche in der Schlagzeile — bei Almschlägen die Biodiversitäts-/LN-Fläche.

    Bewusst nur als Nebenangabe geführt: Welche der mehreren Flächen in einer Almzeile
    die maßgebliche ist, geht aus dem Dokument nicht hervor. Für Flächenvergleiche ist
    der XML-Export die verlässlichere Quelle.
    """
    treffer = re.findall(r"\d+,\d{4}", beschreibung)
    return _flaeche(treffer[-1]) if treffer else None


def _saeubern(text: str) -> list[str]:
    return [z.strip() for z in text.splitlines() if z.strip() and not _ist_rauschen(z.strip())]


def _zusammenfassen(zeilen: list[str]) -> list[str]:
    """Fügt umgebrochene Einträge wieder zusammen.

    Grundstückszeilen sind immer vollständig und werden nie angehängt — sonst würde eine
    Grundstückszeile an einen unvollständigen Schlageintrag geklebt.
    """
    ergebnis: list[str] = []
    puffer = ""
    for zeile in zeilen:
        if zeile.startswith("KG ") or _SUMME.search(zeile):
            if puffer:
                ergebnis.append(puffer)
                puffer = ""
            ergebnis.append(zeile)
            continue
        puffer = f"{puffer} {zeile}".strip() if puffer else zeile
        if _ENDET_MIT_FLAECHE.search(puffer):
            ergebnis.append(puffer)
            puffer = ""
    if puffer:
        ergebnis.append(puffer)
    return ergebnis


def _kopfzeile(text: str) -> str | None:
    for zeile in text.splitlines():
        if zeile.strip().startswith("Erstellt mit Datenbasis"):
            return zeile.strip()
    return None


def lade_aus_text(text: str) -> Grundstuecksliste:
    """Wertet den aus dem PDF extrahierten Text aus."""
    zeilen = _zusammenfassen(_saeubern(text))

    schlaege: list[SchlagBezug] = []
    bezuege: list[Katasterbezug] = []
    betriebsnummer: str | None = None
    aktuelle_fs: tuple[str, str] | None = None
    summe: float | None = None

    def schlag_abschliessen() -> None:
        """Hängt die gesammelten Grundstückszeilen an den zuletzt gelesenen Schlag.

        Nur bei nicht leerem Puffer — sonst würde der abschließende Aufruf am Dateiende
        den letzten Schlag mit einer leeren Liste überschreiben, nachdem der Aufruf an
        der Summenzeile ihn bereits korrekt gefüllt hat.
        """
        if schlaege and bezuege:
            schlaege[-1] = schlaege[-1].model_copy(update={"bezuege": tuple(bezuege)})
        bezuege.clear()

    for zeile in zeilen:
        if (treffer := _SUMME.search(zeile)) is not None:
            schlag_abschliessen()
            summe = _flaeche(treffer.group("flaeche"))
            continue

        if (treffer := _GRUNDSTUECK.match(zeile)) is not None:
            if not schlaege:
                raise KatasterImportFehler(f"Grundstückszeile vor dem ersten Schlag: {zeile!r}")
            bezuege.append(
                Katasterbezug(
                    kg=treffer.group("kg"),
                    grundstueck=treffer.group("gst"),
                    rechtsverhaeltnis=treffer.group("rv"),
                    flaeche_ha=_flaeche(treffer.group("flaeche")),
                )
            )
            continue

        if (treffer := _FELDSTUECK.match(zeile)) is not None:
            schlag_abschliessen()
            betriebsnummer = betriebsnummer or treffer.group("betriebsnummer")
            aktuelle_fs = (treffer.group("betriebsnummer"), treffer.group("fsnr"))
            schlaege.append(
                SchlagBezug(
                    betriebsnummer=aktuelle_fs[0],
                    feldstueck_nummer=aktuelle_fs[1],
                    schlag_nummer=treffer.group("schlagnr"),
                    beschreibung=treffer.group("rest").strip(),
                    schlag_flaeche_ha=_flaeche_aus_beschreibung(treffer.group("rest")),
                )
            )
            continue

        if (treffer := _SCHLAG.match(zeile)) is not None:
            if aktuelle_fs is None:
                raise KatasterImportFehler(f"Schlagzeile vor dem ersten Feldstück: {zeile!r}")
            schlag_abschliessen()
            schlaege.append(
                SchlagBezug(
                    betriebsnummer=aktuelle_fs[0],
                    feldstueck_nummer=aktuelle_fs[1],
                    schlag_nummer=treffer.group("schlagnr"),
                    beschreibung=treffer.group("rest").strip(),
                    schlag_flaeche_ha=_flaeche_aus_beschreibung(treffer.group("rest")),
                )
            )
            continue

        if aktuelle_fs is not None and _ENDET_MIT_FLAECHE.search(zeile):
            # Schlageintrag, dem im extrahierten Text die führende Nummer fehlt. Im
            # Referenzdokument trat das an Seitenumbrüchen auf: Die Nummer steht in einer
            # eigenen Textspalte und geht bei der Extraktion verloren. Die Nummer wird
            # **nicht** aus der Reihenfolge erraten — sie bleibt unbestimmt und wird vom
            # Abgleich gegen den XML-Export als solche gemeldet.
            schlag_abschliessen()
            schlaege.append(
                SchlagBezug(
                    betriebsnummer=aktuelle_fs[0],
                    feldstueck_nummer=aktuelle_fs[1],
                    schlag_nummer=UNBESTIMMT,
                    beschreibung=zeile,
                    schlag_flaeche_ha=_flaeche_aus_beschreibung(zeile),
                )
            )
            continue

        raise KatasterImportFehler(f"Unerwartete Zeile: {zeile!r}")

    schlag_abschliessen()

    if betriebsnummer is None:
        raise KatasterImportFehler(
            "Kein Feldstück gefunden — ist das die Feldstücksliste **mit Grundstücken**?"
        )

    return Grundstuecksliste(
        betriebsnummer=betriebsnummer,
        kopfzeile=_kopfzeile(text),
        schlaege=tuple(schlaege),
        ausgewiesene_summe_ha=summe,
    )


def text_aus_pdf(pfad: str | Path) -> str:
    """Extrahiert den Text. Getrennt gehalten, damit der Parser ohne PDF testbar bleibt."""
    try:
        from pypdf import PdfReader
    except ImportError as fehler:  # pragma: no cover - Abhängigkeit ist deklariert
        raise KatasterImportFehler(
            "pypdf fehlt — 'pip install -e .' im Projektverzeichnis ausführen"
        ) from fehler

    pfad = Path(pfad)
    if not pfad.is_file():
        raise KatasterImportFehler(f"Datei nicht lesbar: {pfad}")
    try:
        leser = PdfReader(str(pfad))
        return "\n".join(seite.extract_text() or "" for seite in leser.pages)
    except Exception as fehler:  # pypdf wirft je nach Defekt Verschiedenes
        raise KatasterImportFehler(f"PDF nicht lesbar: {pfad} ({fehler})") from fehler


def lade_pdf(pfad: str | Path) -> Grundstuecksliste:
    return lade_aus_text(text_aus_pdf(pfad))
