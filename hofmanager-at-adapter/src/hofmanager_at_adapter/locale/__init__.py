"""M0/M4 — Terminologie-Layer de-DE ↔ de-AT.

M0 liefert das Einlesen von Glossar und Quellenregister; der austauschbare
Locale-Mechanismus folgt in M4.
"""

from hofmanager_at_adapter.locale.glossar import (
    UNBELEGT,
    Begriffspaar,
    Quelle,
    lade_begriffspaare,
    lade_quellen,
)

__all__ = ["UNBELEGT", "Begriffspaar", "Quelle", "lade_begriffspaare", "lade_quellen"]
