"""Percorso e nome delle voci di Parma.

I listini non hanno la rilevazione precedente: si uniscono solo le diciture uguali scritte
in modo diverso.  L'annata dei fieni resta nel nome, perche' il listino ne quota due insieme.
"""
from __future__ import annotations

import re

# Inizio del titolo -> titolo breve ("" = basta il comparto).
_GROUPS = (
    ("Formaggio Parmigiano-Reggiano", "Parmigiano-Reggiano scelto 12%, 0-1 per lotti di partita"),
    ("Siero di Latte", ""),
    ("Zangolato", ""),
)


def canonical(category: str, group: str, name: str, note: str = "") -> tuple[str, str]:
    # Il portale scrive "?" al posto delle virgolette tipografiche.
    group = re.sub(r"\?(.+?)\?", r"«\1»", group).strip(" :")
    for start, title in _GROUPS:
        if group.startswith(start):
            group = title
    group = group.removesuffix(", secco, leale, mercantile").removesuffix(", secca, leale, mercantile")
    group = re.sub(r": san[oa]$", "", group).replace("UVE ", "Uve ")
    # Dal luglio 2026 il disciplinare chiede 14 mesi e non 12: e' un altro prodotto.
    group = re.sub(r" \(con stagionatura di (\d+) mesi e oltre.*", r", stagionatura \1 mesi e oltre", group)
    name = name.replace("da caseificio a produttore", "da caseificio produttore")
    return group, name[:1].upper() + name[1:]
