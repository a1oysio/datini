"""Percorso e nome delle voci di Reggio Emilia.

I listini non hanno la rilevazione precedente: si uniscono solo le diciture uguali scritte
in modo diverso.  L'annata si toglie, perche' il listino ne quota una per volta: la serie
continua da un raccolto all'altro.
"""
from __future__ import annotations

import re
from typing import Optional

_GROUPS = (
    ("BOVINI - da macello a peso vivo", "Bovini da macello, a peso vivo"),
    ("BOVINI - da macello a peso morto", "Bovini da macello, a peso morto"),
    ("BOVINI - da allevamento", "Bovini da allevamento e da riproduzione"),
    ("FORAGGI E PAGLIA", "Foraggi e paglia"),
    ("Formaggio Parmigiano Reggiano", "Parmigiano Reggiano scelto 12%, 0-1 per lotti di partita"),
    ("Farine - Cruscami", "Farine, cruscami e sottoprodotti"),
    ("Prezzo latte uso industriale", ""),
)


def canonical(category: str, group: str, name: str, note: str = "") -> Optional[tuple[str, str]]:
    """``(percorso, nome)``; None per le uve, ferme ai prezzi del 2021 in ogni listino."""
    if group.startswith("Uve"):
        return None
    group = group.lstrip("?")       # un carattere perso dalla fonte
    for start, short in _GROUPS:
        if group.startswith(start):
            group = short
            break
    else:
        # Le condizioni di consegna, che cambiano dicitura a fine ottobre 2024: sono nel README.
        group = re.sub(r" *\(.*", "", group)
    name = re.sub(r" 20\d\d\b", "", name.lstrip("?"))
    name = name.replace("tipo OO", "tipo 00").replace("tipo O", "tipo 0").replace("D.O.C (", "D.O.C. (")
    return group, name[:1].upper() + name[1:]
