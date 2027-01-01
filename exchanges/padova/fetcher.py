"""Indice e download dei listini PDF di Padova.

Il sito e' un Plone: la sua API elenca in JSON tutti i documenti di una sezione.  Accanto a
ogni PDF c'e' spesso lo stesso listino in XLS, e a fine mese un PDF con le medie.

    python -m exchanges.padova.fetcher --dest data/padova
"""
from __future__ import annotations

import re
from datetime import date

import requests

from exchanges.bari.fetcher import Bulletin, fetch  # noqa: F401
from exchanges.bologna.fetcher import _HEADERS
from exchanges.padova import LISTS, SOURCE_URL
from exchanges.portale import fetcher as portale

_API = SOURCE_URL.replace(".it/it/", ".it/++api++/it/", 1)
_PAGE = 500         # il massimo che l'API concede
# "Rilevazione uve e vini 25 09 2026", "Rilevazione bovini 07 05 2018.pdf"
_TITLE = re.compile(r"Rilevazion[ei] [a-z ]+(\d{1,2})[ .-](\d{1,2})[ .-](\d{4})(?:\.pdf)?$", re.IGNORECASE)
_OTHER = re.compile(r"Medie |avviso |.*\.(?:xls|doc)x?$", re.IGNORECASE)

# Un PDF con i caratteri illeggibili: i suoi prezzi si prendono dal listino dopo, che li ripete.
_WRONG = {("vini", date(2024, 8, 23))}


def parse_index(items: list[dict], category: str) -> list[Bulletin]:
    """I listini di una sezione, dal piu' vecchio.  Un titolo che non si capisce e' un
    errore: a saltarlo resterebbe un buco muto."""
    found = {}
    for item in items:
        title = " ".join(item["title"].split())
        if _OTHER.match(title):
            continue
        m = _TITLE.match(title)
        if not m:
            raise ValueError(f"titolo non riconosciuto: {title!r}")
        day = date(int(m[3]), int(m[2]), int(m[1]))
        if (category, day) in _WRONG:
            continue
        # Qualche listino del 2018 e del 2019 sta in due cartelle: e' lo stesso PDF.
        found[day] = Bulletin(day, category, item["@id"] + "/@@download/file_principale")
    return [found[d] for d in sorted(found)]


def _items(section: str, timeout: float) -> list[dict]:
    items: list[dict] = []
    while True:
        resp = requests.get(f"{_API}/{section}/@search", timeout=timeout,
                            headers={**_HEADERS, "Accept": "application/json"},
                            params={"portal_type": "Modulo", "sort_on": "path",
                                    "b_size": _PAGE, "b_start": len(items)})
        resp.raise_for_status()
        page = resp.json()
        items += page["items"]
        if len(items) >= page["items_total"]:
            return items
        if not page["items"]:
            raise ValueError(f"indice di {section} incompleto: {len(items)} su {page['items_total']}")


def list_bulletins(timeout: float = 60.0) -> list[Bulletin]:
    out = []
    for category, section in LISTS.items():
        found = parse_index(_items(section, timeout), category)
        if not found:
            raise ValueError(f"nessun listino in {SOURCE_URL}/{section}: la pagina e' cambiata?")
        out += found
    return sorted(out, key=lambda b: (b.date, b.category))


if __name__ == "__main__":
    raise SystemExit(portale.main(list_bulletins, __doc__))
