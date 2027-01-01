"""Scarica i listini dell'olio di oliva della Calabria.

La pagina dei prezzi rimanda a una pagina per anno, dal 2023.  La data e' nel testo del
collegamento ("Riunione del 11/01/2024"), non nel nome del file, che puo' essere sbagliato
("Listino-Olio-11.10.24.pdf"); il parser la confronta con quella del PDF.

I PDF arrivano a blocchi, anche mesi dopo la riunione.  Nel frattempo i prezzi escono nelle
notizie del sito, ma come immagini, che non si leggono.

    python -m exchanges.catanzaro.fetcher --dest data/catanzaro
"""
from __future__ import annotations

import html
import re
import time
from datetime import date
from urllib.parse import urljoin

import requests

from exchanges.bologna.fetcher import _HEADERS, Bulletin, fetch, log_if_empty  # noqa: F401
from exchanges.catanzaro import SOURCE_URL
from exchanges.marche.fetcher import main

_YEAR = re.compile(r'href="([^"]*/listino-olio-anno-(20\d\d)/?)"')
_LINK = re.compile(r'<a [^>]*href="([^"]+\.pdf)"[^>]*>(.*?)</a>', re.DOTALL | re.IGNORECASE)
_TITLE = re.compile(r"Riunione del (\d{1,2})/(\d{1,2})/(\d{4})")

# Il collegamento del 19 dicembre 2024 apre la copia del 12: quel listino online non c'e', e i suoi
# prezzi vengono dalla colonna "riunione precedente" di quello del 9 gennaio.
_WRONG = {date(2024, 12, 19)}


def parse_index(page: str, base: str = SOURCE_URL) -> list[Bulletin]:
    found = {}
    for href, label in _LINK.findall(page):
        m = _TITLE.search(" ".join(html.unescape(re.sub("<[^>]+>", " ", label)).split()))
        if m:
            day = date(int(m[3]), int(m[2]), int(m[1]))
            if day in _WRONG:
                continue
            # Quasi nessun listino ha un numero: vale la settimana dell'anno.
            found[day] = Bulletin(day.isocalendar()[1], day, urljoin(base, html.unescape(href)))
    return [found[d] for d in sorted(found)]


def list_bulletins(timeout: float = 30.0, every_year: bool = False) -> list[Bulletin]:
    """I listini degli ultimi due anni in elenco, o di tutti."""
    def get(url: str) -> requests.Response:
        resp = requests.get(url, headers=_HEADERS, timeout=timeout)
        resp.raise_for_status()
        return resp
    resp = get(SOURCE_URL)
    years = sorted({(y, urljoin(SOURCE_URL, u)) for u, y in _YEAR.findall(resp.text)})
    found: list[Bulletin] = []
    for _, url in years if every_year else years[-2:]:
        time.sleep(0.5)
        resp = get(url)
        found += parse_index(resp.text)
    return log_if_empty(sorted(found, key=lambda b: b.date), resp)


if __name__ == "__main__":
    raise SystemExit(main(lambda: list_bulletins(every_year=True), __doc__))
