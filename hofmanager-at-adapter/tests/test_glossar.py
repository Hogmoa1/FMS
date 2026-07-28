"""M0-Checkpoint: Das Glossar liegt vor und die Lücken sind explizit als Lücken markiert.

Die Tests hier sind kein Selbstzweck. Sie halten genau die Zusage fest, die den
Unterschied zwischen diesem Prototyp und einem generierten Glossar ausmacht:
jede Zeile ist belegt oder als unbelegt gekennzeichnet — nichts dazwischen.
"""

from __future__ import annotations

import pytest

from hofmanager_at_adapter.locale import UNBELEGT, lade_begriffspaare, lade_quellen

MINDESTANZAHL_BEGRIFFSPAARE = 30  # PLAN.md M0


@pytest.fixture(scope="module")
def begriffspaare():
    return lade_begriffspaare()


@pytest.fixture(scope="module")
def quellen():
    return lade_quellen()


def test_mindestens_30_begriffspaare(begriffspaare):
    assert len(begriffspaare) >= MINDESTANZAHL_BEGRIFFSPAARE, (
        f"PLAN.md M0 verlangt mindestens {MINDESTANZAHL_BEGRIFFSPAARE} Begriffspaare, "
        f"gefunden: {len(begriffspaare)}"
    )


def test_nummerierung_ist_lueckenlos(begriffspaare):
    nummern = [paar.nummer for paar in begriffspaare]
    assert nummern == list(range(1, len(nummern) + 1)), (
        "Die Nummerierung der Glossartabelle hat Lücken oder Dubletten — "
        "sie wird in Statusberichten und Rückfragen als Referenz verwendet."
    )


def test_jede_zeile_hat_beide_seiten_gefuellt(begriffspaare):
    leer = [paar.nummer for paar in begriffspaare if not paar.de_de or not paar.de_at]
    assert not leer, (
        f"Leere Begriffszelle in Zeile(n) {leer}. Wo keine Entsprechung bekannt ist, "
        f"gehört {UNBELEGT!r} in die Zelle, keine Leerstelle."
    )


def test_jede_zeile_ist_belegt_oder_ausdruecklich_unbelegt(begriffspaare):
    """Der Kern von PLAN.md §5: kein stillschweigend unbelegter Eintrag."""
    verstoesse = [
        paar.nummer
        for paar in begriffspaare
        if not paar.quellen and not (paar.de_unbelegt or paar.at_unbelegt)
    ]
    assert not verstoesse, (
        f"Zeile(n) {verstoesse} tragen weder eine Quellen-ID noch die Markierung {UNBELEGT!r}."
    )


def test_alle_referenzierten_quellen_sind_registriert(begriffspaare, quellen):
    """Eine Quellen-ID, die nicht in docs/quellen.md steht, ist eine erfundene Quelle."""
    unbekannt = {
        (paar.nummer, quell_id)
        for paar in begriffspaare
        for quell_id in paar.quellen
        if quell_id not in quellen
    }
    assert not unbekannt, f"Nicht in docs/quellen.md registrierte Quellen-IDs: {sorted(unbekannt)}"


def test_quellenregister_ist_vollstaendig(quellen):
    unvollstaendig = [
        quelle.id
        for quelle in quellen.values()
        if not quelle.url.startswith("http") or not quelle.gefunden_am or not quelle.status
    ]
    assert not unvollstaendig, (
        f"Quellen ohne URL, Datum oder Status: {unvollstaendig} — "
        "PLAN.md §7 verlangt für jede Quelle URL und Abrufdatum."
    )


def test_quellenstatus_ist_ein_bekannter_wert(quellen):
    erlaubt = {"INDEX", "GELESEN", "BEOBACHTET", "TOT"}
    unbekannt = {q.id: q.status for q in quellen.values() if q.status not in erlaubt}
    assert not unbekannt, f"Unbekannter Prüfstatus: {unbekannt}. Erlaubt sind {sorted(erlaubt)}."


def test_keine_verwaisten_quellen(quellen, begriffspaare):
    """Registrierte, aber nirgends zitierte Quellen sind zulässig — sie werden nur benannt,
    damit das Register nicht unbemerkt zum Ablageort für Fundstücke wird."""
    zitiert = {quell_id for paar in begriffspaare for quell_id in paar.quellen}
    verwaist = sorted(set(quellen) - zitiert)
    # Bewusst keine Zusicherung, sondern ein sichtbarer Hinweis im Testlauf.
    if verwaist:
        print(f"\nHinweis: {len(verwaist)} registrierte Quelle(n) ohne Zitat: {verwaist}")


def test_unbelegte_stellen_sind_gezaehlt(begriffspaare):
    """Macht den Stand der Lückenhaftigkeit sichtbar, statt ihn zu verstecken."""
    offen = [p.nummer for p in begriffspaare if p.de_unbelegt or p.at_unbelegt]
    print(
        f"\n{len(offen)} von {len(begriffspaare)} Zeilen mit mindestens "
        f"einer offenen Seite: {offen}"
    )
    assert len(offen) < len(begriffspaare), "Kein einziges Begriffspaar ist beidseitig belegt."
