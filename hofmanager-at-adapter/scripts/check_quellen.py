#!/usr/bin/env python3
"""Prüft, ob jede URL aus ``docs/quellen.md`` erreichbar ist (PLAN.md §7).

Warum das ein eigenes Skript ist und nicht Teil der Testsuite: Der Lauf braucht Netz.
Er darf die Testsuite eines Offline-Rechners nicht rot färben. Aufgerufen wird er
bewusst manuell — mindestens einmal vor jeder Auslieferung und einmal je
Regulatorik-Update (PLAN.md §9.1).

Aufruf:
    python scripts/check_quellen.py            # nur berichten
    python scripts/check_quellen.py --strict   # Exit 1, sobald eine URL tot ist

Hinweis für den Entwicklungscontainer: Läuft der Prozess hinter einem
Policy-Proxy, der Behördenhosts blockiert, meldet dieses Skript reihenweise
``403``. Das ist dann eine Aussage über den Proxy, nicht über die Quelle —
in einem solchen Fall darf der Status in ``docs/quellen.md`` **nicht** auf
``TOT`` gesetzt werden.
"""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hofmanager_at_adapter.locale.glossar import lade_quellen  # noqa: E402

ZEITLIMIT_S = 30
KOPFZEILEN = {"User-Agent": "hofmanager-at-adapter Quellenpruefung (Prototyp)"}


def status_von(url: str) -> tuple[int | None, str]:
    """(HTTP-Status, Klartext). Status ist None, wenn gar keine Antwort kam."""
    anfrage = urllib.request.Request(url, headers=KOPFZEILEN, method="GET")
    try:
        with urllib.request.urlopen(anfrage, timeout=ZEITLIMIT_S) as antwort:
            return antwort.status, "ok"
    except urllib.error.HTTPError as fehler:
        return fehler.code, f"HTTP {fehler.code}"
    except urllib.error.URLError as fehler:
        return None, f"nicht erreichbar: {fehler.reason}"
    except OSError as fehler:  # z. B. TLS- oder Proxyfehler
        return None, f"Verbindungsfehler: {fehler}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="Exit 1 bei toter URL")
    argumente = parser.parse_args()

    quellen = lade_quellen()
    if not quellen:
        print("Keine Quellen gefunden — stimmt der Pfad zu docs/quellen.md?", file=sys.stderr)
        return 1

    tot: list[str] = []
    for quell_id, quelle in sorted(quellen.items()):
        if quelle.status == "BEOBACHTET":
            # Kein Webdokument — die URL ist ein Bezeichner, kein abrufbares Ziel.
            print(f"UEBS {quell_id:<24} {'beobachtetes Artefakt':<28} {quelle.url}")
            continue
        code, text = status_von(quelle.url)
        erreichbar = code is not None and code < 400
        print(f"{'OK ' if erreichbar else 'FEHL'} {quell_id:<24} {text:<28} {quelle.url}")
        if not erreichbar:
            tot.append(quell_id)

    pruefbar = sum(1 for q in quellen.values() if q.status != "BEOBACHTET")
    print(
        f"\n{pruefbar - len(tot)}/{pruefbar} pruefbare Quellen erreichbar "
        f"({len(quellen) - pruefbar} beobachtete Artefakte uebersprungen)."
    )
    if tot:
        print("Nicht erreichbar: " + ", ".join(tot))
        print(
            "Vor dem Setzen von Status TOT prüfen, ob nicht der lokale Proxy blockiert "
            "(siehe Kopfkommentar dieses Skripts)."
        )
    return 1 if (tot and argumente.strict) else 0


if __name__ == "__main__":
    raise SystemExit(main())
