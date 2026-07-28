"""Parser für den eAMA-Flächenexport (Feldstücksliste) → Domänenmodell.

Robustheitsleitlinie (PLAN.md M1): Der Parser erkennt Elemente an ihrem **lokalen Namen**
und ignoriert den Namensraum. Grund: Der Namensraum trägt eine Schemaversion
(``.../2016/``); wird sie in einem künftigen Antragsjahr angehoben, soll der Import
weiterlaufen und die Abweichung berichten, statt mit „kein Feldstück gefunden"
abzubrechen.

Was der Parser **nicht** tut:

* Er transformiert keine Koordinaten (PLAN.md §5).
* Er repariert keine Flächen und glättet keine Abweichungen — das ist Sache von
  :mod:`hofmanager_at_adapter.import_ama.pruefung`, und auch dort wird nur berichtet.
* Er deutet keine Codes.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from hofmanager_at_adapter.import_ama.modell import (
    Almangaben,
    Betrieb,
    Feldstueck,
    Geometrie,
    Massnahme,
    Nutzungsart,
    Schlag,
    Zusatzfeld,
)


class ImportFehler(Exception):
    """Der Export ist so nicht lesbar. Harter Abbruch, keine Teilübernahme."""


def _lokal(tag: str) -> str:
    return tag.split("}", 1)[1] if "}" in tag else tag


def _text(element: ET.Element | None) -> str | None:
    if element is None or element.text is None:
        return None
    wert = element.text.strip()
    return wert or None


def _kind(eltern: ET.Element, name: str) -> ET.Element | None:
    for kind in eltern:
        if _lokal(kind.tag) == name:
            return kind
    return None


def _kinder(eltern: ET.Element, name: str) -> list[ET.Element]:
    return [kind for kind in eltern if _lokal(kind.tag) == name]


def _zusatzfelder(eltern: ET.Element, bekannt: set[str]) -> tuple[Zusatzfeld, ...]:
    """Alles, was nicht in ``bekannt`` steht, wird unverändert aufbewahrt."""
    gefunden: list[Zusatzfeld] = []
    for kind in eltern:
        name = _lokal(kind.tag)
        if name in bekannt:
            continue
        gefunden.append(
            Zusatzfeld(
                name=name,
                text=_text(kind),
                roh_xml=ET.tostring(kind, encoding="unicode").strip(),
            )
        )
    return tuple(gefunden)


def _kommazahl(wert: str | None, *, feld: str) -> float | None:
    if wert is None:
        return None
    try:
        return float(wert.replace(",", "."))
    except ValueError as fehler:
        raise ImportFehler(f"{feld}: {wert!r} ist keine Zahl") from fehler


def _koordinaten(poslist: str) -> tuple[tuple[float, float], ...]:
    teile = poslist.split()
    if len(teile) % 2 != 0:
        raise ImportFehler(
            f"Koordinatenliste hat {len(teile)} Werte — "
            "bei srsDimension=2 muss die Anzahl gerade sein"
        )
    try:
        zahlen = [float(t) for t in teile]
    except ValueError as fehler:
        raise ImportFehler(
            f"Koordinatenliste enthält einen nicht numerischen Wert: {fehler}"
        ) from fehler
    return tuple(zip(zahlen[0::2], zahlen[1::2], strict=True))


def _ring(ring_eltern: ET.Element) -> tuple[tuple[float, float], ...]:
    linear_ring = _kind(ring_eltern, "LinearRing")
    if linear_ring is None:
        raise ImportFehler("Ring ohne <LinearRing>")
    poslist = _kind(linear_ring, "posList")
    if poslist is None or not poslist.text:
        raise ImportFehler("<LinearRing> ohne <posList>")
    return _koordinaten(poslist.text)


def _geometrie(geometrie_element: ET.Element | None) -> Geometrie | None:
    if geometrie_element is None:
        return None

    polygon = _kind(geometrie_element, "Polygon")
    if polygon is not None:
        aussen = _kind(polygon, "exterior")
        if aussen is None:
            raise ImportFehler("<Polygon> ohne <exterior>")
        return Geometrie(
            typ="Polygon",
            srs_name=polygon.get("srsName", ""),
            aussenring=_ring(aussen),
            innenringe=tuple(_ring(i) for i in _kinder(polygon, "interior")),
        )

    punkt = _kind(geometrie_element, "Point")
    if punkt is not None:
        pos = _kind(punkt, "pos")
        if pos is None or not pos.text:
            raise ImportFehler("<Point> ohne <pos>")
        koordinaten = _koordinaten(pos.text)
        if len(koordinaten) != 1:
            raise ImportFehler(f"<Point> mit {len(koordinaten)} Koordinatenpaaren statt einem")
        return Geometrie(typ="Point", srs_name=punkt.get("srsName", ""), aussenring=koordinaten)

    # Unbekannter Geometrietyp: nicht raten, sondern melden.
    typen = [_lokal(k.tag) for k in geometrie_element]
    raise ImportFehler(f"Unbekannter Geometrietyp im Export: {typen}")


def _nutzungsart(element: ET.Element | None, *, kontext: str) -> Nutzungsart:
    if element is None:
        raise ImportFehler(f"{kontext}: <nutzungsart> fehlt")
    code = _text(_kind(element, "code"))
    bezeichnung = _text(_kind(element, "bezeichnung"))
    if code is None:
        raise ImportFehler(f"{kontext}: <nutzungsart> ohne <code>")
    return Nutzungsart(code=code, bezeichnung=bezeichnung or "")


def _massnahmen(schlag_element: ET.Element) -> tuple[Massnahme, ...]:
    massnahmen: list[Massnahme] = []

    codes = _text(_kind(schlag_element, "codes"))
    if codes:
        # Beobachtete Bauform: kommasepariert, z. B. "MS,PSMCS".
        for code in (teil.strip() for teil in codes.split(",")):
            if code:
                massnahmen.append(Massnahme(herkunft="codes", code=code))

    variante = _kind(schlag_element, "begruenungsvariante")
    if variante is not None:
        code = _text(_kind(variante, "code"))
        if code is None:
            raise ImportFehler("<begruenungsvariante> ohne <code>")
        massnahmen.append(
            Massnahme(
                herkunft="begruenungsvariante",
                code=code,
                bezeichnung=_text(_kind(variante, "bezeichnung")),
            )
        )

    return tuple(massnahmen)


#: Beobachtete Almangaben. Nur an Schlägen von Almfeldstücken vorhanden.
_ALMFELDER = {
    "ln_anteil",
    "kz_laerchenwiese_jn",
    "flaeche_beschirmung",
    "kz_keine_beschirmung_jn",
}

_BEKANNT_SCHLAG = {
    "nummer",
    "nutzungsart",
    "flaeche_brutto",
    "flaeche_netto",
    "codes",
    "begruenungsvariante",
    "geometrie",
    *_ALMFELDER,
}


def _almangaben(element: ET.Element, *, kontext: str) -> Almangaben | None:
    """Baut die Almangaben, sofern eines der beobachteten Felder vorhanden ist."""
    if not any(_kind(element, name) is not None for name in _ALMFELDER):
        return None
    return Almangaben(
        ln_anteil=_text(_kind(element, "ln_anteil")),
        kz_laerchenwiese=_text(_kind(element, "kz_laerchenwiese_jn")),
        flaeche_beschirmung_ha=_kommazahl(
            _text(_kind(element, "flaeche_beschirmung")), feld=f"{kontext}: flaeche_beschirmung"
        ),
        kz_keine_beschirmung=_text(_kind(element, "kz_keine_beschirmung_jn")),
    )


_BEKANNT_FELDSTUECK = {
    "nummer",
    "betriebsnummer",
    "bezeichnung",
    "nutzungsart",
    "flaeche",
    "geometrie",
    "schlaege",
}
_BEKANNT_WURZEL = {"hauptbetriebsnummer", "bbknummer", "foerderart", "feldstuecke"}


def _schlag(element: ET.Element, *, kontext: str) -> Schlag:
    nummer = _text(_kind(element, "nummer"))
    if nummer is None:
        raise ImportFehler(f"{kontext}: <schlag> ohne <nummer>")
    bezeichner = f"{kontext}, Schlag {nummer}"
    return Schlag(
        nummer=nummer,
        nutzungsart=_nutzungsart(_kind(element, "nutzungsart"), kontext=bezeichner),
        flaeche_brutto_ha=_kommazahl(
            _text(_kind(element, "flaeche_brutto")), feld=f"{bezeichner}: flaeche_brutto"
        ),
        flaeche_netto_ha=_kommazahl(
            _text(_kind(element, "flaeche_netto")), feld=f"{bezeichner}: flaeche_netto"
        ),
        massnahmen=_massnahmen(element),
        almangaben=_almangaben(element, kontext=bezeichner),
        geometrie=_geometrie(_kind(element, "geometrie")),
        zusatzfelder=_zusatzfelder(element, _BEKANNT_SCHLAG),
    )


def _feldstueck(element: ET.Element) -> Feldstueck:
    nummer = _text(_kind(element, "nummer"))
    betriebsnummer = _text(_kind(element, "betriebsnummer"))
    if nummer is None:
        raise ImportFehler("<feldstueck> ohne <nummer>")
    if betriebsnummer is None:
        raise ImportFehler(f"Feldstück {nummer}: <betriebsnummer> fehlt")
    kontext = f"Feldstück {betriebsnummer}/{nummer}"

    flaeche = _kommazahl(_text(_kind(element, "flaeche")), feld=f"{kontext}: flaeche")
    if flaeche is None:
        raise ImportFehler(f"{kontext}: <flaeche> fehlt")

    schlaege_element = _kind(element, "schlaege")
    schlaege = (
        tuple(_schlag(s, kontext=kontext) for s in _kinder(schlaege_element, "schlag"))
        if schlaege_element is not None
        else ()
    )

    return Feldstueck(
        nummer=nummer,
        betriebsnummer=betriebsnummer,
        bezeichnung=_text(_kind(element, "bezeichnung")) or "",
        nutzungsart=_nutzungsart(_kind(element, "nutzungsart"), kontext=kontext),
        flaeche_ha=flaeche,
        geometrie=_geometrie(_kind(element, "geometrie")),
        schlaege=schlaege,
        zusatzfelder=_zusatzfelder(element, _BEKANNT_FELDSTUECK),
    )


def lade_aus_text(xml_text: str | bytes) -> Betrieb:
    """Liest einen Export aus Text oder Bytes.

    Bytes werden bevorzugt: Der Export ist ``ISO-8859-1``-kodiert und deklariert das in
    der XML-Deklaration. Wird er vorher falsch dekodiert, gehen Umlaute in
    Nutzungsartbezeichnungen verloren (``GLÖZ HECKE`` ist ein realer Fall).
    """
    try:
        wurzel = ET.fromstring(xml_text)
    except ET.ParseError as fehler:
        raise ImportFehler(f"Datei ist kein wohlgeformtes XML: {fehler}") from fehler

    if _lokal(wurzel.tag) != "feldstuecksliste":
        raise ImportFehler(
            f"Wurzelelement ist <{_lokal(wurzel.tag)}>, erwartet wurde <feldstuecksliste>. "
            "Wurde eine andere Exportart gewählt?"
        )

    hauptbetriebsnummer = _text(_kind(wurzel, "hauptbetriebsnummer"))
    if hauptbetriebsnummer is None:
        raise ImportFehler("<hauptbetriebsnummer> fehlt — Export ist keinem Betrieb zuzuordnen")

    feldstuecke_element = _kind(wurzel, "feldstuecke")
    feldstuecke = (
        tuple(_feldstueck(fs) for fs in _kinder(feldstuecke_element, "feldstueck"))
        if feldstuecke_element is not None
        else ()
    )

    return Betrieb(
        hauptbetriebsnummer=hauptbetriebsnummer,
        bbknummer=_text(_kind(wurzel, "bbknummer")),
        foerderart=_text(_kind(wurzel, "foerderart")),
        export_datum=wurzel.get("datum"),
        feldstuecke=feldstuecke,
        zusatzfelder=_zusatzfelder(wurzel, _BEKANNT_WURZEL),
    )


def lade_datei(pfad: str | Path) -> Betrieb:
    """Liest einen Export von der Platte. Kodierung kommt aus der XML-Deklaration."""
    pfad = Path(pfad)
    try:
        rohdaten = pfad.read_bytes()
    except OSError as fehler:
        raise ImportFehler(f"Datei nicht lesbar: {pfad} ({fehler})") from fehler
    return lade_aus_text(rohdaten)
