"""Diciture diverse della stessa voce di Pavia, riportate a una sola.

Dai titoli si tolgono unita', annata di produzione e condizioni di vendita, che negli anni
sono scritte in dieci modi ("(merce sfusa)", "(merce sfusa, franco partenza)"…); dai nomi
la resa dei risoni, il peso specifico e le proteine dei cereali, che la commissione
ritocca quasi a ogni raccolto senza cambiare voce.

``NAMES`` unisce una vecchia dicitura alla nuova solo se il primo listino con il nome nuovo
riporta, come rilevazione precedente, il prezzo che aveva quello vecchio.  Restano divise
le voci a cui cambia la sostanza: la denominazione di un vino (O.P. e I.G.T.), l'umidita'
o le aflatossine del granoturco, l'elenco delle varieta' di riso quando ne entra una nuova.
"""
from __future__ import annotations

import re
from typing import Optional

_UNIT = re.compile(r"\[[^\]]*\]?|\([?€]/\w+\)|,? ?Euro/cad\.\]", re.IGNORECASE)
_YEAR = re.compile(r"[-\s]*\bproduz(?:ione|\.)? \d{4}(?:-\d{4})?", re.IGNORECASE)
_VINTAGE = re.compile(r"\s*(?:\((?:prod\. )?20\d\d\)|20\d\d)$")
_YIELD = re.compile(r"\s*\(resa[^)]*\)", re.IGNORECASE)
_SPEC = re.compile(r"\s*\(+\s*(?:p\. ?s\.|prot\.).*")
_IGT = re.compile(r"\bI\.?G\.?T\b\.?")

# Titolo ripulito, in minuscolo -> quello di oggi.
GROUPS = {
    "frumenti teneri": "Frumenti nazionali teneri B.M.A.",
    "frumenti nazionali teneri b.m.a": "Frumenti nazionali teneri B.M.A.",
    "risone: gruppo comuni": "Risone",
    "risone: gruppo semifini": "Risone",
    "risone: gruppo fini": "Risone",
    "risone: gruppo superfini": "Risone",
    "riso: non parboiled": "Riso: non parboiled",
    "vini d.o.c": "Vini D.O.C.",
    "vini i.g.t. e vini senza d.o": "Vini I.G.T. e vini senza D.O.",
}

# (gruppo, vecchia dicitura) -> nuova
NAMES = {
    **{("Risone", old): new for old, new in {
        "Arborio-Volano": "Arborio e similari",
        "Arborio - Volano": "Arborio e similari",
        "Araldo PVe similari": "Araldo PV e similari",
        "Sole e Similari": "Araldo PV e similari",
        "Sole e similari": "Araldo PV e similari",
        "Balilla [Originario]": "Centauro [Originario]",
        "Baldo": "Baldo e similari",
        "Carnaroli e similari": "Carnaroli",
        "Dardo - Luna CL e similari": "Dardo-Luna CL e similari",
        "Dardo -Luna CL e similari": "Dardo-Luna CL e similari",
        "Loto e similari": "Loto",
        "Lungo B - Gladio -similari": "Lungo B",
        "Roma": "Roma e similari",
        "Roma e similari(resa - )": "Roma e similari",
        "S. Andrea": "Sant'Andrea e similari",
        "Thaibonnet": "Lungo B",
        "Thaibonnet - Gladio -similari": "Lungo B",
        "Vialone Nano": "Vialone Nano e similari",
        "Vialone nano": "Vialone Nano e similari",
    }.items()},
    **{("Riso: non parboiled", old): new for old, new in {
        "Originario-similari": "Originario o Tondo",
        "Originario - similari": "Originario o Tondo",
        "Ribe-Loto-similari": "Ribe",
        "Ribe - Loto - similari": "Ribe",
        "Thaibonnet": "Lungo B",
    }.items()},
    ("Riso: Parboiled", "Thaibonnet"): "Lungo B",
    ("Agricoltura Biologica: Risone", "Indica (Thaibonnet, Gladio e Similari)"): "Lungo B",
    ("Agricoltura Biologica: Risone", "Indica (lungo B, Gladio e Similari)"): "Lungo B",
    ("Vini in bottiglie", "Pinot nero vinificato rosato"): "Pinot nero vinificato rosato O.P.",
    ("Piante in piedi", "IMPIANTO DI PIOPPI DA BIOMASSA LEGNOSA PER CIPPATO (con umidità 50%)"):
        "Impianto arboreo da biomassa",
    **{("Tronchi", old): new for old, new in {
        "Per cartiera (da cm.10 in più alla punta)": "Per cartiera (da cm.20 a cm.9)",
        "Per segheria pianta intera (da cm.20 in più alla punta)":
            "Per segheria pianta intera (fino a diametro cm.20)",
        "Per segheria sotto trancia (da cm.18 in più alla punta)":
            "Per segheria sotto trancia (da cm.20 a cm.15)",
        "Per trancia (collaudo da cm.22)": "Per trancia (collaudo)",
        "Per trancia (taglio da cm.20)": "Per trancia (taglio da cm.21)(Con varietà I. 214)",
        "Per trancia (taglio da cm.21)": "Per trancia (taglio da cm.21)(Con varietà I. 214)",
    }.items()},
    ("Uve Mercato Oltrepò Pavese - Uva Nera", "Mezza fina ad indicazione geografica (Barbera)"):
        "Barbera I.G.T.",
}


def _first_upper(text: str) -> str:
    return text[:1].upper() + text[1:]


def canonical(category: str, group: str, name: str, note: str = "") -> Optional[tuple[str, str]]:
    """``(gruppo, nome)`` di oggi; None per le righe che non sono un prodotto agricolo."""
    # "Cascami di frumento tenero (alla rinfusa) [Euro/t]" e' un titolo ripetuto fra le
    # voci; la legna da stufa non e' un prodotto agricolo.
    if name.startswith("Cascami di frumento") or group.startswith("Legna"):
        return None
    group = _YEAR.sub("", _UNIT.sub(" ", group))
    # Farinaccio e tritello sono quotati due volte: sfusi e in sacchi.
    bags = " (in sacchi carta)" if "sacchi carta" in group else ""
    group = re.sub(r"\bnull\b", " ", re.sub(r"\(.*", "", group)).strip(" .:-")
    group = _first_upper(" ".join((group.capitalize() if group.isupper() else group).split()))
    group = GROUPS.get(group.lower(), group) + bags
    name = _SPEC.sub("", _YIELD.sub("", _VINTAGE.sub("", name)))
    name = _first_upper(_IGT.sub("I.G.T.", name).strip())
    return group, NAMES.get((group, name), name)
