"""Scarica i listini settimanali della Borsa Merci di Pescara.

La pagina dei listini ha quelli dell'anno in corso e i collegamenti a una pagina per ogni anno
passato, dal 2017.  Numero e data stanno nel testo del collegamento.

    python -m exchanges.pescara.fetcher --dest data/pescara
"""
from __future__ import annotations

import html
import re
import time
from collections import Counter
from datetime import date
from urllib.parse import urljoin

import requests

from exchanges.bologna.fetcher import _HEADERS, Bulletin, fetch, log_if_empty  # noqa: F401
from exchanges.marche.fetcher import main
from exchanges.pescara import SOURCE_URL

_LINK = re.compile(r'<a[^>]*href="([^"]*output_allegato\.php\?id=\d+)"[^>]*>(.*?)</a>', re.DOTALL)
_YEAR = re.compile(r'href="([^"]*_listini-(20\d\d)\.html)')
# "Listino n. 34 del 14/12/2026", "Listino n° 32 del 16/12/2019", "Listino n. 24 del 10.09.2018",
# "Listino n. 7 del 26/03/201": un anno tronco e' quello degli altri listini della pagina.
_TITLE = re.compile(r"Listino n[.°]? ?(\d+) del (\d{1,2})[/.](\d{1,2})[/.](\d{3,4})")

# Refusi dell'elenco: la data giusta e' quella scritta nel PDF.
_TYPOS = {"n. 14 del 29/95/2017": "n. 14 del 29/05/2017", "n. 1 del 27/10/2020": "n. 1 del 27/01/2020",
          "n. 29 del 16/10/2018": "n. 29 del 15/10/2018"}
# Il n. 23 del 4 settembre 2017 apre la copia del n. 16: quel listino online non c'e'.
_WRONG = {"n. 23 del 04/09/2017"}


def parse_index(page: str, base: str = SOURCE_URL) -> list[Bulletin]:
    titles: dict[str, str] = {}         # un titolo puo' essere spezzato fra due collegamenti uguali
    for href, label in _LINK.findall(page):
        text = html.unescape(re.sub("<[^>]+>", "", label))
        titles[href] = titles.get(href, "") + " ".join(text.split())
    found = {}
    for href, title in titles.items():
        if not title or any(w in title for w in _WRONG):
            continue                    # un'immagine, o un altro listino
        for wrong, right in _TYPOS.items():
            title = title.replace(wrong, right)
        m = _TITLE.match(title)
        if not m:
            raise ValueError(f"titolo non riconosciuto: {title!r}")
        found[href] = m
    years = Counter(m[4] for m in found.values() if len(m[4]) == 4)
    out = []
    for href, m in found.items():
        year = m[4] if len(m[4]) == 4 else years.most_common(1)[0][0]
        out.append(Bulletin(int(m[1]), date(int(year), int(m[3]), int(m[2])), urljoin(base, href)))
    return sorted(out, key=lambda b: b.date)


def list_bulletins(timeout: float = 30.0, every_year: bool = False) -> list[Bulletin]:
    """I listini dell'anno in corso; anche quelli dell'anno prima finche' sono pochi."""
    def get(url: str) -> requests.Response:
        resp = requests.get(url, headers=_HEADERS, timeout=timeout)
        resp.raise_for_status()
        return resp
    resp = get(SOURCE_URL)
    found = parse_index(resp.text)
    years = sorted({(y, urljoin(SOURCE_URL, u)) for u, y in _YEAR.findall(resp.text)}, reverse=True)
    for _, url in years if every_year else years[:1] if len(found) < 5 else []:
        time.sleep(0.5)
        found += parse_index(get(url).text)
    return log_if_empty(sorted(found, key=lambda b: b.date), resp)


if __name__ == "__main__":
    raise SystemExit(main(lambda: list_bulletins(every_year=True), __doc__))
