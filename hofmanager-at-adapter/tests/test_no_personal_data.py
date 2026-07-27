"""PLAN.md §7: „Kein Personenbezug im Repo (Prüfskript vorhanden)."

Das Skript existiert nicht nur — es läuft in der Testsuite mit, damit es nicht
unbemerkt kaputtgeht, und es wird an einem konstruierten Fall gegengeprüft,
damit ein stumm gewordener Prüfer auffällt.
"""

from __future__ import annotations

import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WURZEL / "scripts"))

from check_no_personal_data import pruefe  # noqa: E402


def test_repo_enthaelt_keinen_personenbezug():
    treffer = pruefe(WURZEL)
    assert not treffer, "Möglicher Personenbezug im Repo:\n" + "\n".join(treffer)


def test_pruefer_schlaegt_bei_konstruiertem_fall_an(tmp_path):
    """Gegenprobe. Ohne sie wäre ein Prüfer, der nichts mehr findet, nicht von einem
    sauberen Repo zu unterscheiden."""
    (tmp_path / "beispiel.md").write_text(
        "Kontakt: vorname.nachname@example.at\nBetriebsnummer: 1234567\n",
        encoding="utf-8",
    )
    treffer = pruefe(tmp_path)
    arten = " ".join(treffer)
    assert "E-Mail-Adresse" in arten
    assert "LFBIS-Betriebsnummer" in arten
