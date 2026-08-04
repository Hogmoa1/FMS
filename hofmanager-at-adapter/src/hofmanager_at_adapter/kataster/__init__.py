"""M2 — Katasterbrücke.

Drei Bausteine:

* :mod:`~hofmanager_at_adapter.kataster.pdf_grundstuecke` liest die eAMA-Feldstücksliste
  **mit Grundstücken** und liefert je Schlag den Grundstücksbezug.
* :mod:`~hofmanager_at_adapter.kataster.abgleich` stellt diesen Bezug dem XML-Flächenexport
  gegenüber und listet Abweichungen, statt sie zu glätten.
* :mod:`~hofmanager_at_adapter.kataster.lenksystem` exportiert die Geometrien nach ETRS89 —
  ausschließlich über das BEV-NTv2-Gitter, sonst gar nicht.

Die geometrische Verschneidung mit BEV-Grundstücksgeometrien ist **nicht** enthalten:
Dafür liegen keine DKM-Daten vor. Siehe ``docs/kataster-quelle-schema.md``.
"""

from hofmanager_at_adapter.kataster.abgleich import (
    SCHWELLE_PROZENT,
    Abgleichbericht,
    Schlagabweichung,
    vergleiche,
)
from hofmanager_at_adapter.kataster.lenksystem import (
    BEV_GITTER,
    ZIEL_CRS,
    ZWISCHEN_CRS,
    GitterFehlt,
    Transformationskette,
    Transformationsschritt,
    baue_kette,
    exportiere,
    pruefe_transformationsweg,
)
from hofmanager_at_adapter.kataster.modell import (
    UNBESTIMMT,
    Grundstuecksliste,
    Katasterbezug,
    SchlagBezug,
)
from hofmanager_at_adapter.kataster.pdf_grundstuecke import (
    KatasterImportFehler,
    lade_aus_text,
    lade_pdf,
    text_aus_pdf,
)

__all__ = [
    "BEV_GITTER",
    "SCHWELLE_PROZENT",
    "UNBESTIMMT",
    "Abgleichbericht",
    "GitterFehlt",
    "Grundstuecksliste",
    "KatasterImportFehler",
    "Katasterbezug",
    "SchlagBezug",
    "Schlagabweichung",
    "Transformationskette",
    "Transformationsschritt",
    "ZIEL_CRS",
    "ZWISCHEN_CRS",
    "baue_kette",
    "exportiere",
    "lade_aus_text",
    "lade_pdf",
    "pruefe_transformationsweg",
    "text_aus_pdf",
    "vergleiche",
]
