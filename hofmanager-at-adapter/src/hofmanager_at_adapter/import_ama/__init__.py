"""M1 — eAMA/MFA-Flächenexport (Feldstücksliste) → Domänenmodell.

Der Import liest ausschließlich vom Nutzer manuell exportierte Dateien. Ein
automatisiertes Einloggen oder Abgreifen von eAMA/AMA-Portalen findet nicht statt
(PLAN.md §5).
"""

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
from hofmanager_at_adapter.import_ama.parser import ImportFehler, lade_aus_text, lade_datei
from hofmanager_at_adapter.import_ama.pruefung import Befund, Pruefbericht, Schwere, pruefe

__all__ = [
    "Almangaben",
    "Befund",
    "Betrieb",
    "Feldstueck",
    "Geometrie",
    "ImportFehler",
    "Massnahme",
    "Nutzungsart",
    "Pruefbericht",
    "Schlag",
    "Schwere",
    "Zusatzfeld",
    "lade_aus_text",
    "lade_datei",
    "pruefe",
]
