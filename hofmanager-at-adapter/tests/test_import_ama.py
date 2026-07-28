"""M1-Checkpoint: Import gegen synthetische Fixtures, darunter ein absichtlich fehlerhaftes.

Die Tests bilden die Zusagen aus PLAN.md M1 ab:

* Parser erzeugt die Modelle ``Betrieb``, ``Feldstueck``, ``Schlag``, ``Nutzungsart``,
  ``Massnahme``
* unbekannte Felder werden **erhalten**, nicht verworfen
* Validierung erkennt Flächenabweichungen, ungültige Geometrien und Duplikate

Was hier bewusst **nicht** getestet wird: die fachliche Bedeutung von Codes. Sie ist
nicht belegt (siehe ``docs/eama-export-schema.md``), also gibt es dazu nichts zuzusichern.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from hofmanager_at_adapter.import_ama import (
    Betrieb,
    ImportFehler,
    Schwere,
    lade_aus_text,
    lade_datei,
    pruefe,
)

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"

MINIMAL = FIXTURES / "mfa_minimal.xml"
TYPISCH = FIXTURES / "mfa_typisch.xml"
FOLGEJAHR = FIXTURES / "mfa_folgejahr_unbekannte_felder.xml"
FEHLERHAFT = FIXTURES / "mfa_fehlerhaft.xml"

ALLE_FIXTURES = [MINIMAL, TYPISCH, FOLGEJAHR, FEHLERHAFT]


@pytest.fixture(scope="module")
def minimal() -> Betrieb:
    return lade_datei(MINIMAL)


@pytest.fixture(scope="module")
def typisch() -> Betrieb:
    return lade_datei(TYPISCH)


@pytest.fixture(scope="module")
def folgejahr() -> Betrieb:
    return lade_datei(FOLGEJAHR)


@pytest.fixture(scope="module")
def fehlerhaft() -> Betrieb:
    return lade_datei(FEHLERHAFT)


# --------------------------------------------------------------------- Grundlast


@pytest.mark.parametrize("pfad", ALLE_FIXTURES, ids=lambda p: p.stem)
def test_jede_fixture_ist_lesbar(pfad: Path):
    """Auch die absichtlich fehlerhafte Datei muss *geparst* werden können.

    Fachliche Mängel sind Sache der Prüfung, nicht des Parsers — sonst kann der Nutzer
    nie erfahren, *was* an seinem Export nicht stimmt."""
    betrieb = lade_datei(pfad)
    assert betrieb.hauptbetriebsnummer
    assert betrieb.feldstuecke


def test_minimal_wird_vollstaendig_abgebildet(minimal: Betrieb):
    assert minimal.hauptbetriebsnummer == "9000001"
    assert minimal.foerderart == "MFA2026"
    assert minimal.export_datum == "2026-01-15T08:00:00"
    assert len(minimal.feldstuecke) == 1

    feldstueck = minimal.feldstuecke[0]
    assert feldstueck.bezeichnung == "TESTACKER EINS"
    assert feldstueck.nutzungsart.code == "A"
    assert feldstueck.flaeche_ha == pytest.approx(1.0)
    assert feldstueck.geometrie is not None
    assert feldstueck.geometrie.srs_name == "EPSG:31287"
    # Rechteck 100 m × 100 m, geschlossener Ring → 5 Stützpunkte.
    assert len(feldstueck.geometrie.aussenring) == 5

    schlag = feldstueck.schlaege[0]
    assert schlag.nutzungsart.code == "111"
    assert schlag.flaeche_brutto_ha == pytest.approx(1.0)


def test_minimal_ist_ohne_befund(minimal: Betrieb):
    assert not pruefe(minimal).befunde


# ------------------------------------------------------- Eigenheiten des Exports


def test_feldstuecksnummer_allein_ist_kein_schluessel(typisch: Betrieb):
    """Die Nummer 2 kommt zweimal vor — unter zwei Betriebsnummern.

    Das ist im Referenzexport eines realen Betriebs genauso, und ein Import, der auf
    die Nummer allein schlüsselt, überschreibt hier stillschweigend ein Feldstück."""
    nummern = [fs.nummer for fs in typisch.feldstuecke]
    assert nummern.count("2") == 2

    schluessel = [fs.schluessel for fs in typisch.feldstuecke]
    assert len(set(schluessel)) == len(schluessel)
    assert ("9000001", "2") in schluessel
    assert ("9000002", "2") in schluessel


def test_zweite_betriebsnummer_wird_gefuehrt(typisch: Betrieb):
    assert typisch.betriebsnummern == ("9000001", "9000002")


def test_umlaute_aus_iso_8859_1_bleiben_erhalten(typisch: Betrieb):
    """Die Datei ist ISO-8859-1-kodiert. Wird sie als UTF-8 gelesen, zerfällt ``GLÖZ``."""
    bezeichnungen = {s.nutzungsart.bezeichnung for fs in typisch.feldstuecke for s in fs.schlaege}
    assert "GLÖZ HECKE / UFERGEHÖLZ" in bezeichnungen
    assert "MÄHWIESE/-WEIDE ZWEI NUTZUNGEN" in bezeichnungen


def test_innenring_wird_uebernommen(typisch: Betrieb):
    feldstueck = next(fs for fs in typisch.feldstuecke if fs.nummer == "1")
    assert feldstueck.geometrie is not None
    assert len(feldstueck.geometrie.innenringe) == 1


def test_punktgeometrie_ohne_flaeche(typisch: Betrieb):
    feldstueck = next(fs for fs in typisch.feldstuecke if fs.schluessel == ("9000001", "2"))
    punkt = next(s for s in feldstueck.schlaege if s.geometrie and s.geometrie.ist_punkt)
    assert punkt.flaeche_brutto_ha is None
    assert punkt.flaeche_netto_ha is None
    assert len(punkt.geometrie.aussenring) == 1


def test_massnahmen_aus_beiden_bauformen(typisch: Betrieb):
    feldstueck = next(fs for fs in typisch.feldstuecke if fs.schluessel == ("9000001", "1"))

    schlag1 = feldstueck.schlaege[0]
    assert [m.code for m in schlag1.massnahmen] == ["MS", "PSMCS"]
    assert {m.herkunft for m in schlag1.massnahmen} == {"codes"}

    schlag2 = feldstueck.schlaege[1]
    varianten = [m for m in schlag2.massnahmen if m.herkunft == "begruenungsvariante"]
    assert len(varianten) == 1
    assert varianten[0].code == "394"
    assert varianten[0].bezeichnung == "VARIANTE 2 ÖPUL"


def test_almangaben_werden_typisiert_durchgereicht(typisch: Betrieb):
    alm = next(fs for fs in typisch.feldstuecke if fs.nutzungsart.code == "L")
    schlag = alm.schlaege[0]
    assert schlag.almangaben is not None
    assert schlag.almangaben.ln_anteil == "80% bis 89,9% LN"
    assert schlag.almangaben.flaeche_beschirmung_ha == pytest.approx(0.4)
    # Nicht als bool ausgelegt — ein drittes Kennzeichen soll nicht zu False werden.
    assert schlag.almangaben.kz_laerchenwiese == "N"
    # Almangaben sind bekannt, also gerade *keine* unbekannten Felder.
    assert not schlag.hat_unbekannte_felder


def test_bruttoabzug_wird_berechnet_aber_nicht_gedeutet(typisch: Betrieb):
    alm = next(fs for fs in typisch.feldstuecke if fs.nutzungsart.code == "L")
    assert alm.schlaege[0].beschirmungsabzug_ha == pytest.approx(0.4)
    assert alm.summe_schlaege_brutto_ha == pytest.approx(3.0)
    assert alm.summe_schlaege_netto_ha == pytest.approx(2.4)


# ------------------------------------------------- Robustheit gegen Jahresversionen


def test_angehobener_namensraum_bricht_den_import_nicht(folgejahr: Betrieb):
    """Der Namensraum trägt eine Schemaversion. Wird sie angehoben, muss der Import
    weiterlaufen — sonst fällt der Adapter jedes Jahr aufs Neue aus."""
    assert folgejahr.hauptbetriebsnummer == "9000001"
    assert len(folgejahr.feldstuecke) == 1
    assert folgejahr.anzahl_schlaege == 1


def test_unbekannte_felder_bleiben_auf_allen_ebenen_erhalten(folgejahr: Betrieb):
    assert [z.name for z in folgejahr.zusatzfelder] == ["antragsjahr_neu"]

    feldstueck = folgejahr.feldstuecke[0]
    assert [z.name for z in feldstueck.zusatzfelder] == ["kz_neue_referenz_jn"]
    assert feldstueck.zusatzfelder[0].text == "J"

    schlag = feldstueck.schlaege[0]
    assert [z.name for z in schlag.zusatzfelder] == ["neue_massnahme_2027"]
    # Auch die Teilstruktur überlebt, nicht nur der Name.
    assert "XY9" in schlag.zusatzfelder[0].roh_xml


def test_unbekannte_felder_werden_gemeldet(folgejahr: Betrieb):
    bericht = pruefe(folgejahr)
    schema = [b for b in bericht.befunde if b.kategorie == "Schema"]
    assert len(schema) == 3
    assert all(b.schwere is Schwere.HINWEIS for b in schema)


# ----------------------------------------------------------------- Fehlerfixture


def test_fehlerhafte_fixture_wird_gelesen_und_beanstandet(fehlerhaft: Betrieb):
    bericht = pruefe(fehlerhaft)
    assert bericht.hat_fehler
    assert len(bericht.mit_schwere(Schwere.FEHLER)) >= 4


def test_flaechenabweichung_wird_gelistet_statt_geglaettet(fehlerhaft: Betrieb):
    bericht = pruefe(fehlerhaft)
    abweichungen = [b for b in bericht.befunde if b.kategorie == "Flächensumme"]
    assert len(abweichungen) == 1
    assert "+30.00 %" in abweichungen[0].text

    # Und die Daten bleiben unangetastet: nichts wurde korrigiert.
    feldstueck = fehlerhaft.feldstuecke[0]
    assert feldstueck.flaeche_ha == pytest.approx(1.0)
    assert feldstueck.summe_schlaege_brutto_ha == pytest.approx(1.3)


def test_netto_ueber_brutto_ist_ein_fehler(fehlerhaft: Betrieb):
    texte = [b.text for b in pruefe(fehlerhaft).mit_schwere(Schwere.FEHLER)]
    assert any("übersteigt Bruttofläche" in t for t in texte)


def test_doppelte_schlagnummer_wird_erkannt(fehlerhaft: Betrieb):
    duplikate = [b for b in pruefe(fehlerhaft).befunde if b.kategorie == "Duplikat"]
    assert any("Schlagnummer 1 kommt 2× vor" in b.text for b in duplikate)


def test_offener_ring_wird_erkannt(fehlerhaft: Betrieb):
    texte = [b.text for b in pruefe(fehlerhaft).befunde if b.kategorie == "Geometrie"]
    assert any("nicht geschlossen" in t for t in texte)


def test_selbstschnitt_wird_erkannt(fehlerhaft: Betrieb):
    texte = [b.text for b in pruefe(fehlerhaft).befunde if b.kategorie == "Geometrie"]
    assert any("Self-intersection" in t for t in texte)


# ------------------------------------------------------------- harte Importfehler


@pytest.mark.parametrize(
    ("xml", "erwarteter_hinweis"),
    [
        ("<html><body>keine Feldstücksliste</body></html>", "erwartet wurde <feldstuecksliste>"),
        ("<feldstuecksliste><feldstuecke/></feldstuecksliste>", "hauptbetriebsnummer"),
        ("<feldstuecksliste><hauptbetriebsnummer>1</hauptbetriebsnummer", "wohlgeformtes XML"),
    ],
    ids=["falsche-wurzel", "ohne-betriebsnummer", "kaputtes-xml"],
)
def test_unbrauchbarer_export_bricht_mit_erklaerung_ab(xml: str, erwarteter_hinweis: str):
    """Ein harter Abbruch ist hier richtig — aber er muss sagen, was fehlt."""
    with pytest.raises(ImportFehler, match=erwarteter_hinweis):
        lade_aus_text(xml)


def test_ungerade_koordinatenliste_wird_abgewiesen():
    xml = """<feldstuecksliste xmlns:gml="http://www.opengis.net/gml">
      <hauptbetriebsnummer>9000001</hauptbetriebsnummer>
      <feldstuecke><feldstueck>
        <nummer>1</nummer><betriebsnummer>9000001</betriebsnummer>
        <bezeichnung>X</bezeichnung>
        <nutzungsart><code>A</code><bezeichnung>ACKERLAND</bezeichnung></nutzungsart>
        <flaeche>1.0</flaeche>
        <geometrie><gml:Polygon srsName="EPSG:31287"><gml:exterior><gml:LinearRing>
          <gml:posList srsDimension="2">1.0 2.0 3.0</gml:posList>
        </gml:LinearRing></gml:exterior></gml:Polygon></geometrie>
        <schlaege/>
      </feldstueck></feldstuecke>
    </feldstuecksliste>"""
    with pytest.raises(ImportFehler, match="Anzahl gerade sein"):
        lade_aus_text(xml)


def test_nicht_lesbare_datei_meldet_den_pfad(tmp_path: Path):
    with pytest.raises(ImportFehler, match="nicht lesbar"):
        lade_datei(tmp_path / "gibt-es-nicht.xml")
