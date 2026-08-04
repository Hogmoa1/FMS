"""M2-Checkpoint: Katasterbezug, Flächenabgleich und Lenksystemexport.

Die Zusagen aus PLAN.md M2, soweit sie ohne BEV-Geometrien einlösbar sind:

* Ausgabe je Schlag: Grundstücksliste, Anteile nach Rechtsverhältnis, Restflächenwarnung
* Fälle über 5 % Abweichung werden **gelistet**, nicht stillschweigend geglättet
* Koordinaten werden nur über das BEV-NTv2-Gitter transformiert — sonst gar nicht
"""

from __future__ import annotations

from pathlib import Path

import pytest

from hofmanager_at_adapter.befund import Schwere
from hofmanager_at_adapter.import_ama import lade_datei
from hofmanager_at_adapter.kataster import (
    BEV_GITTER,
    UNBESTIMMT,
    ZIEL_CRS,
    ZWISCHEN_CRS,
    GitterFehlt,
    KatasterImportFehler,
    Transformationskette,
    Transformationsschritt,
    baue_kette,
    exportiere,
    lade_aus_text,
    lade_pdf,
    pruefe_transformationsweg,
    vergleiche,
)
from hofmanager_at_adapter.kataster.lenksystem import _schritt

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"

LISTE_TYPISCH = FIXTURES / "grundstuecksliste_typisch.txt"
LISTE_PDF = FIXTURES / "grundstuecksliste_typisch.pdf"
LISTE_FEHLERHAFT = FIXTURES / "grundstuecksliste_fehlerhaft.txt"
MFA_TYPISCH = FIXTURES / "mfa_typisch.xml"


@pytest.fixture(scope="module")
def liste():
    return lade_aus_text(LISTE_TYPISCH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def liste_fehlerhaft():
    return lade_aus_text(LISTE_FEHLERHAFT.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def betrieb():
    return lade_datei(MFA_TYPISCH)


# ------------------------------------------------------------------ Parser


def test_dokument_wird_vollstaendig_gelesen(liste):
    assert liste.betriebsnummer == "9000001"
    assert liste.betriebsnummern == ("9000001", "9000002")
    assert len(liste.schlaege) == 6
    assert liste.katastralgemeinden == ("99001", "99002", "99003")
    assert liste.ausgewiesene_summe_ha == pytest.approx(5.4)


def test_umgebrochener_schlageintrag_erzeugt_keinen_phantomschlag(liste):
    """``… VARIANTE`` / ``2 ÖPUL 0,5000 DIV`` ist **ein** Eintrag, nicht zwei.

    Ohne die Zusammenfassungsregel entstünde hier ein Schlag mit der Nummer 2 und der
    Fläche des nächsten — ein Fehler, der in einer Flächenbilanz nicht auffällt."""
    nummern = [s.schlag_nummer for s in liste.schlaege if s.feldstueck_nummer == "1"]
    assert nummern == ["1", "2"]

    schlag2 = next(s for s in liste.schlaege if s.schluessel == ("9000001", "1", "2"))
    assert "VARIANTE 2 ÖPUL" in schlag2.beschreibung
    assert schlag2.summe_kataster_ha == pytest.approx(0.5)


def test_fehlender_katasterbezug_bleibt_erhalten(liste):
    """``KG ?, Grundstück ?`` ist die interessanteste Zeile des Dokuments."""
    schlag = next(s for s in liste.schlaege if s.schluessel == ("9000001", "1", "2"))
    unbestimmt = [b for b in schlag.bezuege if b.ist_unbestimmt]
    assert len(unbestimmt) == 1
    assert unbestimmt[0].kg == UNBESTIMMT
    assert unbestimmt[0].flaeche_ha == pytest.approx(0.05)
    assert liste.summe_unbestimmt_ha == pytest.approx(0.05)


def test_zerteilte_flaechenangabe_wird_zusammengesetzt(liste):
    """Die Spaltensetzung zerlegt ``1,0000`` zu ``1,00 00``."""
    schlag = next(s for s in liste.schlaege if s.schluessel == ("9000001", "1", "1"))
    assert [b.flaeche_ha for b in schlag.bezuege] == [pytest.approx(1.0), pytest.approx(0.5)]


def test_zeile_ohne_rechtsverhaeltnis_ist_kein_fehler(liste):
    schlag = next(s for s in liste.schlaege if s.schluessel == ("9000001", "2", "1"))
    assert schlag.bezuege[0].rechtsverhaeltnis is None


def test_verlorene_schlagnummer_wird_nicht_geraten(liste):
    """Am Seitenumbruch geht die Nummer im extrahierten Text verloren.

    Sie aus der Reihenfolge zu ergänzen wäre bequem und falsch."""
    ohne_nummer = [s for s in liste.schlaege if s.schlag_nummer == UNBESTIMMT]
    assert len(ohne_nummer) == 1
    assert "LSE BÄUME" in ohne_nummer[0].beschreibung


def test_rechtsverhaeltnis_wird_gezaehlt_nicht_gedeutet(liste):
    anteile = liste.anteile_nach_rechtsverhaeltnis()
    assert anteile["E"] == pytest.approx(1.0)
    assert anteile["P"] == pytest.approx(3.95)
    assert anteile[None] == pytest.approx(1.05)
    # Keine Schlüssel wie "Eigentum" oder "Pacht" — die Codes bleiben Rohcodes.
    assert set(anteile) <= {"E", "P", "N", None}


def test_grundstuecke_werden_dedupliziert(liste):
    assert liste.grundstuecke() == (
        ("99001", "100/1"),
        ("99001", "100/2"),
        ("99001", "101"),
        ("99002", "200"),
        ("99003", "300/1"),
        ("99003", "300/2"),
    )


def test_pdf_und_text_liefern_dasselbe(liste):
    aus_pdf = lade_pdf(LISTE_PDF)
    assert [s.schluessel for s in aus_pdf.schlaege] == [s.schluessel for s in liste.schlaege]
    assert aus_pdf.summe_kataster_ha == pytest.approx(liste.summe_kataster_ha)
    assert aus_pdf.anteile_nach_rechtsverhaeltnis() == liste.anteile_nach_rechtsverhaeltnis()


@pytest.mark.parametrize(
    ("text", "hinweis"),
    [
        ("KG 99001, Grundstück 1 0,10 00", "vor dem ersten Schlag"),
        ("irgendein Fließtext ohne Struktur", "Unerwartete Zeile"),
    ],
    ids=["grundstueck-ohne-schlag", "fremdes-dokument"],
)
def test_unbrauchbares_dokument_bricht_mit_erklaerung_ab(text: str, hinweis: str):
    with pytest.raises(KatasterImportFehler, match=hinweis):
        lade_aus_text(text)


def test_leeres_dokument_nennt_die_wahrscheinliche_ursache():
    with pytest.raises(KatasterImportFehler, match="mit Grundstücken"):
        lade_aus_text("* *\n")


def test_pdf_pfad_wird_geprueft(tmp_path: Path):
    with pytest.raises(KatasterImportFehler, match="nicht lesbar"):
        lade_pdf(tmp_path / "gibt-es-nicht.pdf")


# ------------------------------------------------------------------ Abgleich


def test_abgleich_ordnet_die_schlaege_zu(betrieb, liste):
    bericht = vergleiche(betrieb, liste)
    # Fünf Schläge in beiden Dokumenten; der Punktgeometrie-Schlag ohne Nummer nicht.
    assert len(bericht.abweichungen) == 5
    assert not bericht.ueber_schwelle


def test_abgleich_meldet_restflaeche_ohne_katasterbezug(betrieb, liste):
    rest = vergleiche(betrieb, liste).bericht.mit_kategorie("Restfläche")
    assert any("0.0500 ha ohne Katasterbezug" in b.text for b in rest)


def test_abgleich_meldet_unaufloesbare_schlagnummer(betrieb, liste):
    zuordnung = vergleiche(betrieb, liste).bericht.mit_kategorie("Zuordnung")
    assert any("nicht aus der Reihenfolge erraten" in b.text for b in zuordnung)
    assert all(b.schwere is Schwere.HINWEIS for b in zuordnung)


def test_abgleich_weist_rechtsverhaeltnis_ohne_deutung_aus(betrieb, liste):
    bericht = vergleiche(betrieb, liste)
    hinweis = bericht.bericht.mit_kategorie("Rechtsverhältnis")[0]
    assert "unbelegt" in hinweis.text
    assert "Pachtquote" in hinweis.text
    assert bericht.anteile_nach_rechtsverhaeltnis["P"] == pytest.approx(3.95)


def test_gleicher_stand_erzeugt_keine_warnung(betrieb, liste):
    """Beide Fixtures tragen den 15.01.2026 — dann ist nichts zu melden."""
    assert not vergleiche(betrieb, liste).bericht.mit_kategorie("Stand")


def test_abweichung_ueber_fuenf_prozent_wird_gelistet(betrieb, liste_fehlerhaft):
    bericht = vergleiche(betrieb, liste_fehlerhaft)
    ueber = bericht.ueber_schwelle
    assert len(ueber) == 1
    abweichung = ueber[0]
    assert abweichung.schluessel == ("9000001", "1", "1")
    # Kataster 0,5 ha gegen MFA-Brutto 1,5 ha.
    assert abweichung.differenz_ha == pytest.approx(-1.0)
    assert abweichung.prozent == pytest.approx(-66.67, abs=0.01)
    assert any(b.kategorie == "Katasterabweichung" for b in bericht.befunde)


def test_schlag_nur_in_der_grundstuecksliste_wird_gemeldet(betrieb, liste_fehlerhaft):
    zuordnung = vergleiche(betrieb, liste_fehlerhaft).bericht.mit_kategorie("Zuordnung")
    treffer = [b for b in zuordnung if "im XML-Export nicht zuzuordnen" in b.text]
    assert len(treffer) == 1
    assert "9000001/9" in treffer[0].betreff
    assert treffer[0].schwere is Schwere.WARNUNG


def test_verschiedene_betriebe_werden_nicht_verglichen(betrieb, liste):
    fremd = liste.model_copy(update={"betriebsnummer": "9000099"})
    bericht = vergleiche(betrieb, fremd)
    assert bericht.bericht.hat_fehler
    assert not bericht.abweichungen
    assert "verschiedenen Betrieben" in bericht.befunde[0].text


def test_zusammenfassung_nennt_die_schwelle(betrieb, liste_fehlerhaft):
    assert "über 5 % Abweichung" in vergleiche(betrieb, liste_fehlerhaft).zusammenfassung()


# ------------------------------------------------------------- Lenksystem


def test_export_verweigert_ohne_bev_gitter(betrieb):
    """Der Kern von PLAN.md §5: lieber kein Export als ein stillschweigend ungenauer.

    Läuft dieser Test in einer Umgebung mit installiertem Gitter, ist das Verweigern
    nicht mehr erwartbar — dann prüft er stattdessen, dass der gegangene Weg vollständig
    dokumentiert wird."""
    try:
        kette = pruefe_transformationsweg()
    except GitterFehlt as fehler:
        assert "Helmert" in str(fehler)
        assert "projsync" in str(fehler)
        assert "at_bev_AT_GIS_GRID" in str(fehler)
        with pytest.raises(GitterFehlt):
            exportiere(betrieb)
        return

    geojson = exportiere(betrieb)
    transformation = geojson["hofmanager_at_adapter"]["transformation"]
    assert transformation["schritte"][0]["gitter"]
    assert len(transformation["schritte"]) == len(kette.schritte) == 2
    assert geojson["type"] == "FeatureCollection"
    assert geojson["features"]


def test_kette_geht_immer_ueber_etrs89():
    """Nie direkt von MGI nach WGS 84 — auch wenn PROJ das anbietet.

    Der direkte Weg meldet **kein** fehlendes Gitter und liefert klaglos einen
    Helmert-Weg. Die Zwischenstation ETRS89 ist die Stelle, an der sich das
    verhindern lässt; sie darf nicht wegoptimiert werden."""
    with pytest.raises(GitterFehlt) as fehler:
        baue_kette("EPSG:31287", "EPSG:4326")
    # Der Abbruch kommt aus Schritt 1, nicht aus einem direkten Weg zum Ziel.
    assert "EPSG:31287 → EPSG:4258" in str(fehler.value)
    assert "4326" not in str(fehler.value)


def test_zweiter_schritt_ist_eine_datumsaequivalenz():
    """ETRS89 → WGS 84 ist kein Rechenschritt, sondern eine erklärte Gleichwertigkeit.

    Dieser Schritt braucht kein Gitter und läuft deshalb auch hier — er ist der
    einzige Teil der Kette, der ohne die BEV-Datei prüfbar ist."""
    schritt, transformer = _schritt(ZWISCHEN_CRS, ZIEL_CRS, gitter_pflicht=False)
    assert "ETRS89 to WGS 84" in schritt.beschreibung
    assert schritt.gitter == ()
    # PROJ gibt für diese Äquivalenz eine Unsicherheit von 1 m an.
    assert schritt.genauigkeit_m == pytest.approx(1.0)
    # Und sie verschiebt die Koordinaten tatsächlich nicht.
    lon, lat = transformer.transform(13.0, 47.5)
    assert (lon, lat) == pytest.approx((13.0, 47.5))


def test_bestimmender_schritt_wird_benannt():
    """Der ungenaueste Schritt begrenzt die Kette und muss im Export stehen."""
    schritt_grid = Transformationsschritt(
        von_crs="EPSG:31287",
        nach_crs="EPSG:4258",
        beschreibung="… MGI to ETRS89 (8) …",
        genauigkeit_m=0.05,
        gitter=(BEV_GITTER,),
    )
    schritt_aequivalenz, _ = _schritt(ZWISCHEN_CRS, ZIEL_CRS, gitter_pflicht=False)
    kette = Transformationskette((schritt_grid, schritt_aequivalenz))

    assert kette.quell_crs == "EPSG:31287"
    assert kette.ziel_crs.endswith("4326")
    assert kette.bestimmender_schritt is schritt_aequivalenz

    als_dict = kette.als_dict()
    assert als_dict["genauigkeit_begrenzt_durch"]["genauigkeit_m"] == pytest.approx(1.0)
    assert als_dict["schritte"][0]["gitter"] == [BEV_GITTER]


def test_ziel_etrs89_bleibt_einstufig():
    """Wer ETRS89 will, bekommt keinen überflüssigen zweiten Schritt."""
    with pytest.raises(GitterFehlt) as fehler:
        baue_kette("EPSG:31287", ZWISCHEN_CRS)
    assert "EPSG:31287 → EPSG:4258" in str(fehler.value)


def test_gemischte_koordinatensysteme_werden_abgewiesen(betrieb):
    feldstueck = betrieb.feldstuecke[0]
    verbogen = feldstueck.geometrie.model_copy(update={"srs_name": "EPSG:31256"})
    betrieb_gemischt = betrieb.model_copy(
        update={
            "feldstuecke": (
                feldstueck.model_copy(update={"geometrie": verbogen}),
                *betrieb.feldstuecke[1:],
            )
        }
    )
    with pytest.raises(GitterFehlt, match="Gemischte Koordinatensysteme"):
        exportiere(betrieb_gemischt)


def test_export_ohne_geometrie_wird_abgewiesen(betrieb):
    ohne = betrieb.model_copy(update={"feldstuecke": ()})
    with pytest.raises(GitterFehlt, match="keine Geometrie"):
        exportiere(ohne)
