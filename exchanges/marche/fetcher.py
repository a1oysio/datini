"""Scarica i listini settimanali delle Marche dal sito di AGER.

Una sola pagina li elenca tutti dal marzo 2019.  La data e' nel nome del file, mese prima del
giorno ("Listino-prezzi-Marche-12232026.pdf"), e il parser la confronta con quella del PDF.
Tre settimane sono in Excel o in JPG: le riempie la colonna "precedente" del listino dopo.

    python -m exchanges.marche.fetcher --dest data/marche
"""
from __future__ import annotations

import html
import re
import sys
from datetime import date
from urllib.parse import urljoin

import requests

from exchanges.bologna.fetcher import _HEADERS, _UPLOADED, Bulletin, fetch, log_if_empty
from exchanges.marche import SOURCE_URL

_LINK = re.compile(r'href="([^"]*/Listino-prezzi-Marche-(\d{2})(\d{2})(\d{4})[^"/]*)"', re.IGNORECASE)


def parse_index(page: str, base: str = SOURCE_URL) -> list[Bulletin]:
    found: dict[date, Bulletin] = {}
    for href, m, d, y in _LINK.findall(page):
        uploaded = _UPLOADED.search(href)
        if y < "2019" and uploaded:
            y = uploaded[1]             # "Marche-01042003.pdf", del gennaio 2023
        day = date(int(y), int(m), int(d))
        if href.lower().endswith(".pdf"):
            # I listini non hanno un numero: vale la settimana dell'anno.
            found.setdefault(day, Bulletin(day.isocalendar()[1], day, urljoin(base, html.unescape(href))))
    return [found[d] for d in sorted(found)]


def list_bulletins(timeout: float = 30.0) -> list[Bulletin]:
    resp = requests.get(SOURCE_URL, headers=_HEADERS, timeout=timeout)
    resp.raise_for_status()
    return log_if_empty(parse_index(resp.text), resp)


def main(bulletins, doc: str) -> int:
    import argparse
    import time
    from pathlib import Path
    ap = argparse.ArgumentParser(description=doc)
    ap.add_argument("--dest", type=Path, required=True)
    ap.add_argument("--sleep", type=float, default=0.5)
    args = ap.parse_args()
    failed = 0
    for b in bulletins():
        if (args.dest / str(b.date.year) / b.filename).exists():
            continue
        status, path = fetch(b, args.dest)
        if path is None:
            failed += 1
            print(f"  ! {b.date} n. {b.number}: stato {status}  {b.url}", file=sys.stderr)
        time.sleep(args.sleep)
    print(f"  non scaricati: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(list_bulletins, __doc__))
