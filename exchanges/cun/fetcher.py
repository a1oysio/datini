"""Scarica i listini della CUN del grano duro.

La pagina della CUN mostra solo l'ultimo listino; l'archivio e' riservato agli
utenti registrati e qui non si tocca.  Una settimana persa la recupera la colonna
"precedente" del listino dopo (vedi ``pipeline/bologna.py``).

Lo storico, da scaricare una volta sola per la ricostruzione, viene dalle copie che
la Camera di Commercio di Bologna pubblica per legge sul suo sito.  Non c'e' una
pagina che le elenchi, ma gli indirizzi sono regolari: si prova ogni giorno di riunione.

    python -m exchanges.cun.fetcher --dest data/cun-grano-duro
"""
from __future__ import annotations

import argparse
import html
import re
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote, unquote, urljoin

import requests

from exchanges.bologna.fetcher import _HEADERS, Bulletin, fetch, log_if_empty
from exchanges.cun import SOURCE_URL

FIRST = date(2026, 3, 30)
_LINK = re.compile(r'(?:href|data)="(/listini/[^"]+\.pdf)"', re.IGNORECASE)
_DAY = re.compile(r"/(\d{4}-\d{2}-\d{2})_[^/]*$")

_BOLOGNA = "https://www.bo.camcom.it/sites/default/files/"
_FOLDER = ("borsa-merci-e-rilevazione-prezzi/listino-dei-prezzi-settimanali/"
           "anno-{d:%Y}/listini_cungranoduro/")
_NAME = "Listino%20CUN%20Grano%20Duro%20{d:%d.%m.%Y}.pdf"
_COPIES = (_BOLOGNA + _FOLDER + _NAME, _BOLOGNA + _FOLDER + "{d:%Y-%m-%d}_" + _NAME,
           _BOLOGNA + _NAME)


def _bulletin(day: date, url: str) -> Bulletin:
    # I listini non hanno un numero: vale la settimana dell'anno.
    return Bulletin(day.isocalendar()[1], day, url)


def parse_index(page: str, base: str = SOURCE_URL) -> list[Bulletin]:
    found = {}
    for href in _LINK.findall(page):
        href = unquote(html.unescape(href))
        m = _DAY.search(href)
        if m:
            day = date.fromisoformat(m[1])
            found[day] = _bulletin(day, urljoin(base, quote(href)))
    return [found[d] for d in sorted(found)]


def list_bulletins(timeout: float = 30.0) -> list[Bulletin]:
    resp = requests.get(SOURCE_URL, headers=_HEADERS, timeout=timeout)
    resp.raise_for_status()
    return log_if_empty(parse_index(resp.text), resp)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dest", type=Path, required=True)
    ap.add_argument("--sleep", type=float, default=0.5)
    args = ap.parse_args()

    got, missing, day = 0, [], FIRST
    while day <= date.today():
        # La riunione e' il lunedi', o il martedi' quando il lunedi' e' festivo.
        for d in (day, day + timedelta(1)):
            for copy in _COPIES:
                status, path = fetch(_bulletin(d, copy.format(d=d)), args.dest)
                if status not in (200, 404):
                    print(f"  ! {d}: stato {status}")
                    return 1
                if path:
                    break
                time.sleep(args.sleep)
            if path:
                got += 1
                break
        else:
            missing.append(day.isoformat())
        day += timedelta(7)
    print(f"  listini: {got}; settimane senza copia: {', '.join(missing) or 'nessuna'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
