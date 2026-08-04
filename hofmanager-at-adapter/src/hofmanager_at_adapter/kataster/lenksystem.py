"""Export der Schlaggeometrien für Lenksysteme: MGI → **ETRS89** → WGS 84.

PLAN.md §5 und M2 geben den Weg vor: Für Lenksysteme wird **über das BEV-NTv2-Gitter**
transformiert, nicht über einen direkten 7-Parameter-Ansatz.

Der Export erzwingt deshalb eine **zweistufige Kette** und baut nie eine direkte
Verbindung von der Quelle zum Ziel:

1. ``EPSG:31287`` → ``EPSG:4258`` (ETRS89) — **muss** über ein vorhandenes NTv2-Gitter
   laufen, sonst Abbruch. Hier steckt der eigentliche Datumsübergang.
2. ``EPSG:4258`` → ``EPSG:4326`` (WGS 84) — die von PROJ geführte Datumsäquivalenz
   ``ETRS89 to WGS 84 (1)``. Kein Gitter, keine Rechnung, ein Etikettenwechsel.

Warum nicht direkt? Weil PROJ für ``EPSG:31287`` → ``EPSG:4326`` einen Helmert-Weg
anbietet und dabei **kein fehlendes Gitter meldet**. Wer direkt transformiert, bekommt
klaglos Zahlen, die um den systematischen MGI-Verzug danebenliegen — und nichts an der
Ausgabe verrät es. Die Zwischenstation ist genau die Stelle, an der sich das verhindern
lässt.

**Zur Genauigkeit, ohne Schönfärberei.** Schritt 2 trägt eine von PROJ angegebene
Unsicherheit von 1,0 m; er dominiert damit die Kette. Das entwertet Schritt 1 aber nicht:
Schritt 1 beseitigt eine *systematische*, örtlich variierende Verzerrung, Schritt 2
erklärt lediglich zwei Realisierungen für gleichwertig. Die verbleibende Unsicherheit ist
ein gleichmäßiger Datumsoffset, keine Verzeichnung des Feldstücks. Für die Fahrspur ist
das ein anderer Fehler als ein Helmert-Restklaffen — siehe ``docs/lenksystem.md``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyproj import CRS, Transformer
from pyproj.transformer import TransformerGroup

from hofmanager_at_adapter.import_ama.modell import Betrieb, Geometrie

#: Von PROJ erwarteter Name des BEV-Transformationsgitters (GIS-Grid 2021).
BEV_GITTER = "at_bev_AT_GIS_GRID_2021_09_28.tif"

#: Pflichtstation der Kette. Über sie läuft der Datumsübergang mit dem NTv2-Gitter.
ZWISCHEN_CRS = "EPSG:4258"

#: Standardziel: WGS 84, geographisch. Terminals und GNSS-Empfänger arbeiten darin.
ZIEL_CRS = "EPSG:4326"


class GitterFehlt(Exception):
    """Der Transformationsweg über das BEV-Gitter ist nicht verfügbar."""


@dataclass(frozen=True)
class Transformationsschritt:
    von_crs: str
    nach_crs: str
    beschreibung: str
    genauigkeit_m: float | None
    gitter: tuple[str, ...]

    def als_dict(self) -> dict[str, Any]:
        return {
            "von": self.von_crs,
            "nach": self.nach_crs,
            "operation": self.beschreibung,
            "genauigkeit_m": self.genauigkeit_m,
            "gitter": list(self.gitter),
        }


@dataclass(frozen=True)
class Transformationskette:
    """Der tatsächlich gegangene Weg — gehört in jeden Export, der ausgeliefert wird."""

    schritte: tuple[Transformationsschritt, ...]

    @property
    def quell_crs(self) -> str:
        return self.schritte[0].von_crs

    @property
    def ziel_crs(self) -> str:
        return self.schritte[-1].nach_crs

    @property
    def bestimmender_schritt(self) -> Transformationsschritt | None:
        """Der Schritt mit der größten angegebenen Unsicherheit.

        Er begrenzt, was die Kette insgesamt leisten kann. Ihn zu benennen ist ehrlicher
        als eine gerechnete Gesamtzahl, die eine Genauigkeit suggeriert, für die es keine
        gemeinsame Fehlerrechnung gibt.
        """
        mit_angabe = [s for s in self.schritte if s.genauigkeit_m is not None]
        return max(mit_angabe, key=lambda s: s.genauigkeit_m) if mit_angabe else None

    def als_dict(self) -> dict[str, Any]:
        bestimmend = self.bestimmender_schritt
        return {
            "quell_crs": self.quell_crs,
            "ziel_crs": self.ziel_crs,
            "schritte": [s.als_dict() for s in self.schritte],
            "genauigkeit_begrenzt_durch": (
                {
                    "schritt": f"{bestimmend.von_crs} → {bestimmend.nach_crs}",
                    "operation": bestimmend.beschreibung,
                    "genauigkeit_m": bestimmend.genauigkeit_m,
                }
                if bestimmend
                else None
            ),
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


def _schritt(
    von_crs: str, nach_crs: str, *, gitter_pflicht: bool
) -> tuple[Transformationsschritt, Transformer]:
    """Baut einen einzelnen Kettenschritt und prüft ihn.

    ``gitter_pflicht=True`` gilt für den Datumsübergang: Dort ist ein gitterloser Weg
    unzulässig, auch wenn PROJ ihn klaglos anbietet.
    """
    gruppe = TransformerGroup(von_crs, nach_crs, always_xy=True, allow_ballpark=False)
    fehlend = _fehlende_gitter(gruppe)

    if gitter_pflicht and fehlend:
        raise GitterFehlt(
            f"Schritt {von_crs} → {nach_crs}: Der genaueste Weg ist nicht verfügbar, weil "
            f"folgende Gitterdatei(en) fehlen: {', '.join(fehlend)}.\n"
            "Ohne sie würde PROJ auf eine Helmert-Transformation ausweichen — für einen "
            "Lenksystemexport nicht zulässig (PLAN.md §5).\n" + _hinweis_zur_beschaffung(fehlend)
        )

    if not gruppe.transformers:
        raise GitterFehlt(
            f"PROJ kennt keinen zulässigen Weg von {von_crs} nach {nach_crs} "
            "(Näherungswege sind ausgeschlossen)."
        )

    beste = gruppe.transformers[0]
    gitter = _verwendete_gitter(beste)

    if gitter_pflicht and not gitter:
        raise GitterFehlt(
            f"Schritt {von_crs} → {nach_crs} benutzt kein Transformationsgitter, sondern: "
            f"{beste.description}.\n"
            "Für den Datumsübergang ist das nicht zulässig (PLAN.md §5) — die Abweichung "
            "eines Helmert-Ansatzes liegt in der Größenordnung, in der sich eine Fahrspur "
            "sichtbar verschiebt.\n" + _hinweis_zur_beschaffung(fehlend)
        )

    schritt = Transformationsschritt(
        von_crs=CRS.from_user_input(von_crs).to_string(),
        nach_crs=CRS.from_user_input(nach_crs).to_string(),
        beschreibung=beste.description,
        genauigkeit_m=beste.accuracy
        if beste.accuracy is not None and beste.accuracy >= 0
        else None,
        gitter=gitter,
    )
    transformer = Transformer.from_crs(von_crs, nach_crs, always_xy=True, allow_ballpark=False)
    return schritt, transformer


def baue_kette(
    quell_crs: str, ziel_crs: str = ZIEL_CRS
) -> tuple[Transformationskette, list[Transformer]]:
    """Baut die Kette Quelle → ETRS89 → Ziel.

    Es wird **nie** direkt von der Quelle zum Ziel transformiert, auch wenn PROJ das
    anbietet. Ist das Ziel bereits ETRS89, bleibt es bei einem Schritt.
    """
    zwischen = CRS.from_user_input(ZWISCHEN_CRS)
    ziel = CRS.from_user_input(ziel_crs)

    schritt1, transformer1 = _schritt(quell_crs, ZWISCHEN_CRS, gitter_pflicht=True)
    if ziel == zwischen:
        return Transformationskette((schritt1,)), [transformer1]

    schritt2, transformer2 = _schritt(ZWISCHEN_CRS, ziel_crs, gitter_pflicht=False)
    return Transformationskette((schritt1, schritt2)), [transformer1, transformer2]


def pruefe_transformationsweg(
    quell_crs: str = "EPSG:31287", ziel_crs: str = ZIEL_CRS
) -> Transformationskette:
    """Prüft die Kette, ohne zu transformieren. Wirft :class:`GitterFehlt`, wenn sie nicht trägt."""
    kette, _ = baue_kette(quell_crs, ziel_crs)
    return kette


def _transformiere_ring(
    ring: tuple[tuple[float, float], ...], transformer: list[Transformer]
) -> list[list[float]]:
    x, y = zip(*ring, strict=True)
    for schritt in transformer:
        x, y = schritt.transform(x, y)
    return [[round(a, 9), round(b, 9)] for a, b in zip(x, y, strict=True)]


def _als_geojson_geometrie(geometrie: Geometrie, transformer: list[Transformer]) -> dict[str, Any]:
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
    """Erzeugt eine GeoJSON-FeatureCollection, standardmäßig in WGS 84.

    ``nur_feldstuecke=True`` liefert Außengrenzen statt Einzelschläge — für die Fahrspur
    ist meist die Feldstücksgrenze die maßgebliche Kontur.

    GeoJSON ist bewusst das Ausgabeformat: neutral, prüfbar, ohne Herstellerbindung. Ob
    das Terminal ISOXML, Shapefile oder KML erwartet, ist eine offene Frage an die
    Gegenseite und wird hier nicht geraten (``docs/lenksystem.md``).
    """
    quell_crs = _einheitliches_quell_crs(betrieb)
    kette, transformer = baue_kette(quell_crs, ziel_crs)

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
            "transformation": kette.als_dict(),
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
