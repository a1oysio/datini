"""Il nome di una voce, senza i rimandi alle note e con una grafia sola per prodotto."""
from __future__ import annotations

import re

_NOTES = re.compile(r"(?: \((?:\d|\*)\))+$")
_SAME = {
    "Uve": {
        "Colli Euganei moscato DOC": "Colli Euganei Moscato DOC",
        "Pinot Bianco Grigio Chardonnay atto al taglio": "Pinot Bianco Grigio Chardonnay atto al taglio Prosecco DOC",
    },
    "Vini": {
        # Tre nomi di seguito, mai insieme, con prezzi continui.
        "Pinot Nero IGT": "Pinot Nero atto al taglio con Prosecco DOC",
        "Pinot Nero IGT (atto al taglio con prosecco DOC)": "Pinot Nero atto al taglio con Prosecco DOC",
        "Pinot Nero atto al taglio con prosecco DOC": "Pinot Nero atto al taglio con Prosecco DOC",
    },
}


def canonical(group: str, name: str, unit: str) -> str:
    name = _NOTES.sub("", " ".join(name.split()))
    name = _SAME.get(group, {}).get(name, name)
    # Fino al 15 gennaio 2021 era a ettogrado, poi a litro: due serie, o il prezzo cambierebbe unita'.
    if group == "Vini" and name.startswith("Pinot Nero") and unit == "EUR/grado-hL":
        name += " (a ettogrado)"
    return name
