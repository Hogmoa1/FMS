"""Export der Schlaggeometrien für Lenksysteme: MGI → ETRS89 über das BEV-NTv2-Gitter.

PLAN.md §5 und M2 sind an dieser Stelle eindeutig: Für Lenksysteme wird **über das
BEV-NTv2-Gitter** transformiert, nicht über einen direkten 7-Parameter-Ansatz. Der
Unterschied ist keine Feinheit — er liegt im Bereich, in dem sich eine Fahrspur
sichtbar verschiebt.

Genau hier liegt die Falle: PROJ transformiert **auch ohne** Gitter. Fehlt die
Gitterdatei, wählt es stillschweigend eine Helmert-Transformation und liefert Zahlen,
die plausibel aussehen. Dieses Modul verweigert deshalb den Dienst, statt still
schlechter zu werden:

* Meldet PROJ auch nur einen Weg als „nicht verfügbar, weil Gitter fehlt", bricht der
  Export mit :class:`GitterFehlt` ab — samt Name, Bezugsquelle und Ablageort.
* Der **gewählte** Weg muss selbst ein vorhandenes Gitter benutzen. Diese zweite Prüfung
  ist die entscheidende: Nach ``EPSG:4326`` vermisst PROJ gar kein Gitter und liefert
  ungefragt einen Helmert-Weg — eine reine „fehlt etwas?"-Prüfung ließe das durch.
* ``allow_ballpark=False`` schließt zusätzlich Näherungswege aus.
* Der verwendete Weg wandert samt Gitternamen und Genauigkeit in den Export.

Ein Export, der einmal ohne Gitter durchgelaufen ist, lässt sich später nicht mehr von
einem korrekten unterscheiden. Deshalb der harte Abbruch.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyproj import CRS, Transformer
from pyproj.transformer import TransformerGroup

from hofmanager_at_adapter.import_ama.modell import Betrieb, Geometrie

#: Von PROJ erwarteter Name des BEV-Transformationsgitters (GIS-Grid 2021).
BEV_GITTER = "at_bev_AT_GIS_GRID_2021_09_28.tif"

#: Zielsystem für den Lenksystemexport: ETRS89 in geographischen Koordinaten.
#: ANNAHME: Terminals erwarten geographische Koordinaten. Ob das konkrete Terminal
#: ETRS89 oder WGS84 verlangt, ist offen — beide fallen in Österreich um Größenordnungen
#: auseinander, die für ein Lenksystem relevant sind. Siehe ``docs/lenksystem.md``.
ZIEL_CRS = "EPSG:4258"


class GitterFehlt(Exception):
    """Der Transformationsweg über das BEV-Gitter ist nicht verfügbar."""


@dataclass(frozen=True)
class Transformationsweg:
    """Der tatsächlich verwendete Weg — gehört in jeden Export, der ausgeliefert wird."""

    quell_crs: str
    ziel_crs: str
    beschreibung: str
    genauigkeit_m: float | None
    verwendete_gitter: tuple[str, ...]

    def als_dict(self) -> dict[str, Any]:
        return {
            "quell_crs": self.quell_crs,
            "ziel_crs": self.ziel_crs,
            "operation": self.beschreibung,
            "genauigkeit_m": self.genauigkeit_m,
            "gitter": list(self.verwendete_gitter),
        }


def _fehlende_gitter(gruppe: TransformerGroup) -> list[str]:
    return sorted(
        {
            gitter.short_name
            for operation in gruppe.unavailable_operations
            for gitter in operation.grids
        }
    )


def _verwendete_gitter(transformer: Transformer) -> tuple[str, ...]:
    """Gitterdateien, die der Transformer tatsächlich benutzt — und die vorhanden sind."""
    return tuple(
        sorted(
            {
                gitter.short_name
                for operation in (transformer.operations or ())
                for gitter in operation.grids
                if gitter.available
            }
        )
    )


def _hinweis_zur_beschaffung(fehlend: list[str]) -> str:
    liste = ", ".join(fehlend) if fehlend else BEV_GITTER
    return (
        "Abhilfe, eine der beiden:\n"
        f"  1. projsync --file {liste}\n"
        "  2. Gitterdatei vom BEV beziehen (GIS-Grid 2021, Quelle Q-BEV-GISGRID-2021 in "
        "docs/quellen.md) und in das PROJ-Datenverzeichnis legen; den Pfad zeigt\n"
        '     python -c "import pyproj; print(pyproj.datadir.get_data_dir())"\n'
        "Danach diesen Export erneut ausführen."
    )


def pruefe_transformationsweg(
    quell_crs: str = "EPSG:31287", ziel_crs: str = ZIEL_CRS
) -> Transformationsweg:
    """Stellt sicher, dass tatsächlich über ein NTv2-Gitter transformiert wird.

    Zwei Prüfungen, und die zweite ist die wichtigere:

    1. PROJ darf keinen Weg kennen, den es mangels Gitterdatei nicht gehen kann.
    2. Der **gewählte** Weg muss selbst ein vorhandenes Gitter benutzen.

    Punkt 2 ist nicht redundant. Für manche Ziel-CRS — ``EPSG:4326`` etwa — meldet PROJ
    gar kein fehlendes Gitter und liefert klaglos einen Helmert-Weg. Eine Prüfung, die
    nur auf fehlende Gitter schaut, ließe genau diesen Fall durch, und der Export sähe
    aus wie jeder andere.
    """
    gruppe = TransformerGroup(quell_crs, ziel_crs, always_xy=True, allow_ballpark=False)
    fehlend = _fehlende_gitter(gruppe)

    if fehlend:
        raise GitterFehlt(
            "Der genaueste Transformationsweg ist nicht verfügbar, weil folgende "
            f"Gitterdatei(en) fehlen: {', '.join(fehlend)}.\n"
            "Ohne sie würde PROJ auf eine Helmert-Transformation ausweichen — für ein "
            "Lenksystem nicht zulässig (PLAN.md §5).\n" + _hinweis_zur_beschaffung(fehlend)
        )

    if not gruppe.transformers:
        raise GitterFehlt(
            f"PROJ kennt keinen zulässigen Weg von {quell_crs} nach {ziel_crs} "
            "(Näherungswege sind ausgeschlossen)."
        )

    beste = gruppe.transformers[0]
    gitter = _verwendete_gitter(beste)
    if not gitter:
        raise GitterFehlt(
            f"Der von PROJ gewählte Weg von {quell_crs} nach {ziel_crs} benutzt kein "
            f"Transformationsgitter, sondern: {beste.description}.\n"
            "Für einen Lenksystemexport ist das nicht zulässig (PLAN.md §5) — die "
            "Abweichung eines Helmert-Ansatzes liegt in der Größenordnung, in der sich "
            "eine Fahrspur sichtbar verschiebt.\n"
            f"Hinweis: Nach {ZIEL_CRS} (ETRS89) führt der gitterbasierte Weg; nach "
            "EPSG:4326 (WGS 84) meldet PROJ kein fehlendes Gitter und weicht still aus.\n"
            + _hinweis_zur_beschaffung(fehlend)
        )

    return Transformationsweg(
        quell_crs=CRS.from_user_input(quell_crs).to_string(),
        ziel_crs=CRS.from_user_input(ziel_crs).to_string(),
        beschreibung=beste.description,
        genauigkeit_m=beste.accuracy if beste.accuracy and beste.accuracy >= 0 else None,
        verwendete_gitter=gitter,
    )


def _transformiere_ring(
    ring: tuple[tuple[float, float], ...], transformer: Transformer
) -> list[list[float]]:
    x, y = zip(*ring, strict=True)
    lon, lat = transformer.transform(x, y)
    return [[round(a, 9), round(b, 9)] for a, b in zip(lon, lat, strict=True)]


def _als_geojson_geometrie(geometrie: Geometrie, transformer: Transformer) -> dict[str, Any]:
    if geometrie.ist_punkt:
        return {
            "type": "Point",
            "coordinates": _transformiere_ring(geometrie.aussenring, transformer)[0],
        }
    ringe = [_transformiere_ring(geometrie.aussenring, transformer)]
    ringe += [_transformiere_ring(ring, transformer) for ring in geometrie.innenringe]
    return {"type": "Polygon", "coordinates": ringe}


def exportiere(
    betrieb: Betrieb,
    *,
    ziel_crs: str = ZIEL_CRS,
    nur_feldstuecke: bool = False,
) -> dict[str, Any]:
    """Erzeugt eine GeoJSON-FeatureCollection in ETRS89.

    ``nur_feldstuecke=True`` liefert Außengrenzen statt Einzelschläge — für die Fahrspur
    ist meist die Feldstücksgrenze die maßgebliche Kontur.

    GeoJSON ist bewusst das Ausgabeformat: neutral, prüfbar, ohne Herstellerbindung. Ob
    das Terminal ISOXML, Shapefile oder KML erwartet, ist eine offene Frage an die
    Gegenseite und wird hier nicht geraten (``docs/lenksystem.md``).
    """
    quell_crs = _einheitliches_quell_crs(betrieb)
    weg = pruefe_transformationsweg(quell_crs, ziel_crs)
    transformer = Transformer.from_crs(quell_crs, ziel_crs, always_xy=True, allow_ballpark=False)

    features: list[dict[str, Any]] = []
    for feldstueck in betrieb.feldstuecke:
        if feldstueck.geometrie is not None:
            features.append(
                {
                    "type": "Feature",
                    "geometry": _als_geojson_geometrie(feldstueck.geometrie, transformer),
                    "properties": {
                        "ebene": "feldstueck",
                        "betriebsnummer": feldstueck.betriebsnummer,
                        "feldstueck_nummer": feldstueck.nummer,
                        "bezeichnung": feldstueck.bezeichnung,
                        "nutzungsart_code": feldstueck.nutzungsart.code,
                        "flaeche_ha": feldstueck.flaeche_ha,
                    },
                }
            )
        if nur_feldstuecke:
            continue
        for schlag in feldstueck.schlaege:
            if schlag.geometrie is None:
                continue
            features.append(
                {
                    "type": "Feature",
                    "geometry": _als_geojson_geometrie(schlag.geometrie, transformer),
                    "properties": {
                        "ebene": "schlag",
                        "betriebsnummer": feldstueck.betriebsnummer,
                        "feldstueck_nummer": feldstueck.nummer,
                        "schlag_nummer": schlag.nummer,
                        "nutzungsart_code": schlag.nutzungsart.code,
                        "nutzungsart": schlag.nutzungsart.bezeichnung,
                        "flaeche_brutto_ha": schlag.flaeche_brutto_ha,
                    },
                }
            )

    return {
        "type": "FeatureCollection",
        "features": features,
        # Der Transformationsweg wandert mit. Wer den Export später prüft, soll nicht
        # rekonstruieren müssen, wie die Koordinaten entstanden sind.
        "hofmanager_at_adapter": {
            "zweck": "Lenksystem",
            "transformation": weg.als_dict(),
            "hinweis": (
                "Erinnerungs- und Arbeitshilfe, keine Vermessungsleistung. Vor dem "
                "Einsatz am Terminal gegen eine bekannte Referenz prüfen."
            ),
        },
    }


def _einheitliches_quell_crs(betrieb: Betrieb) -> str:
    """Ermittelt das Quell-CRS und weigert sich bei gemischten Angaben."""
    vorkommen = {
        geometrie.srs_name
        for feldstueck in betrieb.feldstuecke
        for geometrie in (
            feldstueck.geometrie,
            *(schlag.geometrie for schlag in feldstueck.schlaege),
        )
        if geometrie is not None and geometrie.srs_name
    }
    if not vorkommen:
        raise GitterFehlt("Der Export enthält keine Geometrie mit CRS-Angabe.")
    if len(vorkommen) > 1:
        raise GitterFehlt(
            f"Gemischte Koordinatensysteme im Export: {sorted(vorkommen)}. "
            "Eine gemeinsame Transformation wäre hier eine Annahme — bitte klären."
        )
    return vorkommen.pop()
