"""Scarica i listini mensili di Bolzano dal sito dell'IRE.

Una pagina sola elenca quelli dal gennaio 2025.  Anno e mese sono nel nome del file
("listino-prezzi-ingrosso-2026-6.pdf"); la data della rilevazione e' l'ultimo giorno del mese.

    python -m exchanges.bolzano.fetcher --dest data/bolzano
"""
from __future__ import annotations

import re
from calendar import monthrange
from datetime import date
from urllib.parse import urljoin

import requests

from exchanges.bologna.fetcher import _HEADERS, Bulletin, fetch, log_if_empty  # noqa: F401
from exchanges.bolzano import SOURCE_URL
from exchanges.marche.fetcher import main

_LINK = re.compile(r'href="([^"]*/listino-prezzi-ingrosso-(\d{4})-(\d{1,2})\.pdf)"')


def month_end(year: int, month: int) -> date:
    return date(year, month, monthrange(year, month)[1])


def parse_index(page: str, base: str = SOURCE_URL) -> list[Bulletin]:
    found = {}
    for href, y, m in _LINK.findall(page):
        day = month_end(int(y), int(m))
        found[day] = Bulletin(int(m), day, urljoin(base, href))
    return [found[d] for d in sorted(found)]


def list_bulletins(timeout: float = 30.0) -> list[Bulletin]:
    resp = requests.get(SOURCE_URL, headers=_HEADERS, timeout=timeout)
    resp.raise_for_status()
    return log_if_empty(parse_index(resp.text), resp)


if __name__ == "__main__":
    raise SystemExit(main(list_bulletins, __doc__))
