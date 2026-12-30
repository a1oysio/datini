"""Percorso e nome delle voci di Piacenza.

I listini non hanno la rilevazione precedente: si uniscono solo le diciture uguali scritte
in modo diverso.  L'annata si toglie, perche' il listino ne quota una per volta: la serie
continua da un raccolto all'altro.
"""
from __future__ import annotations

import re
from typing import Optional

_YEARS = re.compile(r",? *(?:- *)?(?:\b(?:di )?produzione(?: locale)? |\bannata |(?<=- )|(?<=\w ))(?:20\d\d)(?:/20\d\d)*\b")
_IBR = re.compile(r" *\(SE SPROVVISTI DI I\.B\.R\..*?\)")
# Condizioni di consegna, uguali per tutto il listino: sono nel README.
_TERMS = re.compile(r" *\((?:da produttore a grossista|franco molino, posto su veicolo)\)")
_GROUPS = (
    ("Frumento di grano Tenero", "Frumento tenero nazionale"),
    ("Frumento di grano Duro", "Frumento duro nazionale"),
    ("Formaggio Grana Padano", "Grana Padano"),
    ("Burro", "Burro"),
    ("Vino a Denominazione di Origine Controllata COLLI PIACENTINI", "Vini DOC Colli Piacentini"),
    ("COLLI PIACENTINI In Bottiglia", "Vini DOC Colli Piacentini in bottiglia (0,75 l, cartone da 12)"),
    ("Vino a Denominazione di Origine Controllata", "Vini DOC"),
)


def _undated(text: str) -> str:
    text = re.sub(r"(di produzione locale) 20\d\d", r"\1", text)
    return " ".join(_YEARS.sub("", text).split()).rstrip(" -")


def canonical(category: str, group: str, name: str, note: str = "") -> Optional[tuple[str, str]]:
    """``(percorso, nome)``; None per la legna da ardere, che non e' un prezzo agricolo."""
    if "Legna " in group:
        return None
    section, _, title = group.rpartition(" > ")
    title = _undated(_TERMS.sub("", title)).strip(" :")
    for start, short in _GROUPS:
        if title.startswith(start):
            rest = title[len(start):]
            title = short + (rest if rest.startswith((" in cisterna", " in damigiana", " in bottiglia")) else "")
            break
    title = re.sub(r" - N\.B\..*\)$", ")", title)
    name = _undated(_IBR.sub("", name)).replace("proteine maggiori del 11%", "proteine min 11%")
    if category == "14":
        section = "Da allevamento" if "allevamento" in section else "Da macello"
        title = title.replace("Genelaogico", "Genealogico")
        # Sotto il titolo dei baliotti la fonte mette anche gli animali piu' grandi.
        if title.startswith("Vitelli da latte (baliotti)"):
            if name.startswith("Vitelloni"):
                title = "Vitelloni da ingrasso"
            elif name.startswith(("Manz", "Vacche")):
                title = "Manze, manzette e vacche da latte"
    elif category == "32":
        title = {"Uve per la preparazione di": "Uve per vini DOC",
                 "Uve per la preparazione dei Vini DOC Colli Piacentini": "Uve per vini DOC Colli Piacentini",
                 "Uve per la preparazione di Vini da Tavola": "Uve per vini da tavola"}.get(title, title)
        name = name.replace("per la preparazione dei Vini DOC Colli Piacentini ", "")
    return " > ".join(filter(None, (section, title))), name[:1].upper() + name[1:]
